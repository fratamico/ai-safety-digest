"""LLM-based relevance judging using OpenRouter."""

from typing import List, Dict, Any, Optional
import json
import hashlib
import os
from ..models import Article


class LLMJudge:
    """Uses a small LLM to judge article relevance, novelty, and usefulness."""
    
    def __init__(self, config: dict = None):
        """
        Initialize the LLM judge.
        
        Args:
            config: Configuration dictionary with OpenRouter settings
        """
        self.config = config or {}
        self.api_key = self.config.get("api_key") or os.getenv("OPENROUTER_API_KEY")
        self.model = self.config.get("model", "google/gemini-2.5-flash-lite")  # Cheap, fast model
        self.base_url = "https://openrouter.ai/api/v1/chat/completions"
        self.batch_size = self.config.get("batch_size", 10)
        self.cache = {}  # Simple in-memory cache (could use file cache later)
        self.enabled = self.config.get("enabled", True) and self.api_key is not None
    
    def judge(self, articles: List[Article]) -> List[Article]:
        """
        Judge articles for relevance, novelty, and usefulness.
        
        Args:
            articles: List of articles to judge
            
        Returns:
            Articles with LLM scores added to metadata
        """
        if not self.enabled:
            print("Warning: LLM judge disabled or no API key. Skipping LLM judging.")
            return articles
        
        if not articles:
            return articles
        
        # Process in batches
        for i in range(0, len(articles), self.batch_size):
            batch = articles[i:i + self.batch_size]
            self._judge_batch(batch)
        
        return articles
    
    def _judge_batch(self, articles: List[Article]):
        """Judge a batch of articles in a single API call."""
        # Check cache first
        uncached = []
        for article in articles:
            cache_key = self._get_cache_key(article)
            if cache_key in self.cache:
                article.metadata = article.metadata or {}
                article.metadata['llm_scores'] = self.cache[cache_key]
            else:
                uncached.append(article)
        
        if not uncached:
            return
        
        # Build batch prompt
        messages = self._build_batch_prompt(uncached)
        
        # Call OpenRouter API
        try:
            response = self._call_openrouter(messages)
            results = self._parse_response(response, uncached)
            
            # Store in cache and article metadata
            for article, scores in zip(uncached, results):
                cache_key = self._get_cache_key(article)
                self.cache[cache_key] = scores
                article.metadata = article.metadata or {}
                article.metadata['llm_scores'] = scores
                
        except Exception as e:
            print(f"Error in LLM judging: {e}")
            # Fallback: assign default scores
            for article in uncached:
                article.metadata = article.metadata or {}
                article.metadata['llm_scores'] = {
                    'relevance': 1,
                    'novelty': 1,
                    'usefulness': 1,
                    'reason': 'Error in LLM judging',
                    'llm_score': 0.5
                }
    
    def _build_batch_prompt(self, articles: List[Article]) -> List[Dict[str, str]]:
        """Build a batch prompt for multiple articles."""
        items_text = []
        for i, article in enumerate(articles):
            # Truncate content to 500 chars
            content = article.content[:500] if article.content else ""
            if len(article.content) > 500:
                content += "..."
            
            items_text.append(f"""
Item {i+1}:
Title: {article.title}
Source: {article.source}
Content: {content}
""")
        
        prompt = f"""You are judging articles for relevance to AI safety, red teaming, evaluations, and alignment research.

For each item below, rate:
- relevance (0-3): How relevant is this to AI safety/red teaming/evals/alignment?
- novelty (0-3): How novel/interesting is this content?
- usefulness_for_industry_safety_work (0-3): How useful would this be for practitioners doing safety work?

Return a JSON array with one object per item, each with: relevance, novelty, usefulness_for_industry_safety_work, and reason (one sentence).

Items to judge:
{''.join(items_text)}

Return only valid JSON, no other text."""
        
        return [
            {"role": "system", "content": "You are a helpful assistant that judges article relevance. Always return valid JSON."},
            {"role": "user", "content": prompt}
        ]
    
    def _call_openrouter(self, messages: List[Dict[str, str]]) -> Dict[str, Any]:
        """Call OpenRouter API."""
        import requests
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/red-teaming-digest",  # Optional
            "X-Title": "Red Teaming Digest"  # Optional
        }
        
        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": 0.3,  # Lower temperature for more consistent judging
        }
        
        response = requests.post(self.base_url, json=payload, headers=headers, timeout=30)
        response.raise_for_status()
        return response.json()
    
    def _parse_response(self, response: Dict[str, Any], articles: List[Article]) -> List[Dict[str, Any]]:
        """Parse OpenRouter response and extract scores."""
        content = response["choices"][0]["message"]["content"].strip()
        
        # Try to extract JSON (might be wrapped in markdown code blocks)
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        try:
            results = json.loads(content)
            if not isinstance(results, list):
                results = [results]
            
            # Ensure we have the right number of results
            while len(results) < len(articles):
                results.append({
                    "relevance": 1,
                    "novelty": 1,
                    "usefulness_for_industry_safety_work": 1,
                    "reason": "Missing from LLM response"
                })
            
            # Compute llm_score for each
            for result in results:
                relevance = result.get("relevance", 1) / 3.0
                novelty = result.get("novelty", 1) / 3.0
                usefulness = result.get("usefulness_for_industry_safety_work", 1) / 3.0
                
                llm_score = (0.6 * relevance) + (0.3 * novelty) + (0.1 * usefulness)
                result["llm_score"] = llm_score
            
            return results[:len(articles)]
            
        except json.JSONDecodeError as e:
            print(f"Error parsing LLM response: {e}")
            print(f"Response content: {content[:200]}...")
            # Return default scores
            return [{
                "relevance": 1,
                "novelty": 1,
                "usefulness_for_industry_safety_work": 1,
                "reason": "Error parsing response",
                "llm_score": 0.5
            } for _ in articles]
    
    def _get_cache_key(self, article: Article) -> str:
        """Generate cache key from article URL."""
        return hashlib.md5(article.url.encode()).hexdigest()

