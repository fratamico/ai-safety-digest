"""Cheap heuristic pre-filter to reduce candidate pool before LLM judging."""

from typing import List, Dict, Any
from datetime import datetime, timedelta
from ..models import Article


class PreFilter:
    """Cheap heuristic pre-filter to reduce candidates before expensive LLM calls."""
    
    def __init__(self, config: dict = None):
        """
        Initialize the pre-filter.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        
        # Pre-filter keywords (smaller, focused list)
        self.keywords = self.config.get("prefilter_keywords", [
            "red teaming", "red team", "evals", "evaluation", "alignment",
            "jailbreak", "safety", "robustness", "misuse", "abuse",
            "adversarial", "vulnerability", "incident", "governance"
        ])
        
        # Relevant arXiv categories
        self.relevant_categories = self.config.get("relevant_categories", [
            "cs.ai", "cs.cr", "cs.cl", "cs.lg", "cs.cy", "stat.ml"
        ])
        
        # Trusted safety sources (always keep)
        self.trusted_sources = self.config.get("trusted_sources", [
            "anthropic", "openai", "deepmind", "lesswrong", "alignmentforum",
            "miri", "partnershiponai"
        ])
        
        # Social signal sources (Reddit, HN)
        self.social_sources = self.config.get("social_sources", [
            "reddit", "hackernews"
        ])
        
        # Days to look back
        self.days_back = self.config.get("prefilter_days_back", 60)
    
    def filter(self, articles: List[Article]) -> List[Article]:
        """
        Apply cheap heuristic filters to reduce candidate pool.
        
        Args:
            articles: List of all articles
            
        Returns:
            Filtered list of articles that pass at least one heuristic
        """
        if not articles:
            return []
        
        filtered = []
        cutoff_date = datetime.now() - timedelta(days=self.days_back)
        # Make cutoff_date timezone-aware for comparison
        if cutoff_date.tzinfo is None:
            cutoff_date = cutoff_date.replace(tzinfo=None)
        
        for article in articles:
            # Parse article date
            try:
                article_date = datetime.fromisoformat(article.date.replace('Z', '+00:00'))
                # Make timezone-naive for comparison if needed
                if article_date.tzinfo is not None:
                    article_date = article_date.replace(tzinfo=None)
            except:
                # If date parsing fails, assume recent
                article_date = datetime.now()
                if article_date.tzinfo is not None:
                    article_date = article_date.replace(tzinfo=None)
            
            # Check if article passes any filter
            passes = False
            
            # 1. Recency filter: Keep items from last N days
            if article_date >= cutoff_date:
                passes = True
            
            # 2. Keyword filter: At least one keyword match
            if self._has_keyword_match(article):
                passes = True
            
            # 3. Category filter: arXiv items in relevant categories
            if self._has_relevant_category(article):
                passes = True
            
            # 4. Social signal: Keep Reddit/HN items
            if article.source.lower() in [s.lower() for s in self.social_sources]:
                passes = True
            
            # 5. Trusted sources: Always keep from trusted sources
            if self._is_trusted_source(article):
                passes = True
            
            if passes:
                # Compute cheap heuristic scores (for later use, not for filtering)
                article.metadata = article.metadata or {}
                article.metadata['prefilter_scores'] = {
                    'recency_score': self._score_recency(article, cutoff_date),
                    'keyword_score': self._score_keywords(article),
                    'category_score': self._score_categories(article),
                    'social_score': self._score_social(article),
                    'trusted_source_score': self._score_trusted_source(article),
                }
                filtered.append(article)
        
        return filtered
    
    def _has_keyword_match(self, article: Article) -> bool:
        """Check if article has at least one keyword match."""
        text = f"{article.title} {article.content}".lower()
        return any(keyword.lower() in text for keyword in self.keywords)
    
    def _has_relevant_category(self, article: Article) -> bool:
        """Check if article has relevant categories (mainly for arXiv)."""
        if not article.metadata or article.source.lower() != "arxiv":
            return False
        
        categories = article.metadata.get("categories", [])
        if not categories:
            return False
        
        category_text = " ".join(str(c).lower() for c in categories)
        return any(cat.lower() in category_text for cat in self.relevant_categories)
    
    def _is_trusted_source(self, article: Article) -> bool:
        """Check if article is from a trusted source."""
        source_lower = article.source.lower()
        url_lower = article.url.lower()
        
        # Check source name
        if any(trusted.lower() in source_lower for trusted in self.trusted_sources):
            return True
        
        # Check URL for trusted domains
        trusted_domains = [
            "anthropic.com", "openai.com", "deepmind.com",
            "lesswrong.com", "alignmentforum.org", "intelligence.org",
            "partnershiponai.org"
        ]
        return any(domain in url_lower for domain in trusted_domains)
    
    def _score_recency(self, article: Article, cutoff_date: datetime) -> float:
        """Score based on recency (0-1, newer = higher)."""
        try:
            article_date = datetime.fromisoformat(article.date.replace('Z', '+00:00'))
            # Make timezone-naive for comparison
            if article_date.tzinfo is not None:
                article_date = article_date.replace(tzinfo=None)
        except:
            article_date = datetime.now()
            if article_date.tzinfo is not None:
                article_date = article_date.replace(tzinfo=None)
        
        now = datetime.now()
        days_old = (now - article_date).days
        if days_old < 0:
            days_old = 0
        
        # Score: 1.0 for today, decreasing linearly to 0.0 at cutoff
        if days_old >= self.days_back:
            return 0.0
        
        return 1.0 - (days_old / self.days_back)
    
    def _score_keywords(self, article: Article) -> float:
        """Score based on keyword matches (0-1)."""
        title_lower = article.title.lower()
        content_lower = article.content.lower()
        
        title_matches = sum(1 for kw in self.keywords if kw.lower() in title_lower)
        content_matches = sum(1 for kw in self.keywords if kw.lower() in content_lower)
        
        # Weighted: title 2x, content 1x
        weighted = (title_matches * 2.0) + content_matches
        return min(1.0, weighted / 4.0)  # Normalize to 0-1
    
    def _score_categories(self, article: Article) -> float:
        """Score based on relevant categories (0-1)."""
        if not article.metadata or article.source.lower() != "arxiv":
            return 0.0
        
        categories = article.metadata.get("categories", [])
        if not categories:
            return 0.0
        
        category_text = " ".join(str(c).lower() for c in categories)
        matches = sum(1 for cat in self.relevant_categories if cat.lower() in category_text)
        
        if matches > 0:
            return min(1.0, 0.5 + (matches * 0.25))
        return 0.0
    
    def _score_social(self, article: Article) -> float:
        """Score based on social signal (0-1)."""
        if article.source.lower() in [s.lower() for s in self.social_sources]:
            # Could enhance this with upvotes/engagement if available
            return 0.5  # Base score for social sources
        return 0.0
    
    def _score_trusted_source(self, article: Article) -> float:
        """Score based on trusted source (0-1)."""
        if self._is_trusted_source(article):
            return 1.0
        return 0.0

