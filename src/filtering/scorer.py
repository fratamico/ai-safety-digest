"""Article scoring based on relevance and quality."""

from typing import List
from ..models import Article


class ArticleScorer:
    """Scores articles based on keywords, source credibility, and novelty."""
    
    def __init__(self, config: dict = None):
        """
        Initialize the scorer with configuration.
        
        Args:
            config: Configuration dictionary with keywords, source_weights, etc.
        """
        self.config = config or {}
        self.keywords = self.config.get("keywords", [
            "red teaming", "red team", "ai safety", "alignment",
            "evaluation", "eval", "adversarial", "jailbreak",
            "misuse", "incident", "vulnerability", "robustness",
            "interpretability", "transparency", "governance",
            "anthropic", "openai", "deepmind", "safety research"
        ])
        self.source_weights = self.config.get("source_weights", {
            "arxiv": 0.8,
            "anthropic": 1.0,
            "openai": 1.0,
            "deepmind": 1.0,
            "news": 0.6,
            "github": 0.7,
        })
        # Relevant arXiv categories for AI safety
        self.relevant_categories = self.config.get("relevant_categories", [
            "cs.ai", "cs.cr", "cs.cy", "cs.lg", "stat.ml"
        ])
    
    def score(self, article: Article) -> float:
        """
        Score an article based on relevance and quality.
        
        Args:
            article: Article to score
            
        Returns:
            Score between 0.0 and 1.0
        """
        keyword_score = self._score_keywords(article)
        source_score = self._score_source(article)
        category_score = self._score_categories(article)
        
        # Combine scores (weighted average)
        # Category score boosts articles with relevant categories
        final_score = (keyword_score * 0.6) + (source_score * 0.25) + (category_score * 0.15)
        
        return min(1.0, max(0.0, final_score))
    
    def _score_keywords(self, article: Article) -> float:
        """
        Score based on keyword matches in title, content, and metadata.
        
        Uses weighted scoring:
        - Title matches: 2x weight (titles are more important)
        - Content matches: 1x weight
        - Metadata matches (categories, tags, authors): 0.5x weight
        """
        title_lower = article.title.lower()
        content_lower = article.content.lower()
        
        # Build metadata text from available fields
        metadata_text = ""
        if article.metadata:
            # Include categories/tags (e.g., arXiv categories, RSS tags)
            categories = article.metadata.get("categories", [])
            tags = article.metadata.get("tags", [])
            authors = article.metadata.get("authors", [])
            
            if categories:
                metadata_text += " " + " ".join(str(c).lower() for c in categories)
            if tags:
                metadata_text += " " + " ".join(str(t).lower() for t in tags)
            if authors:
                # Join author names
                author_text = " ".join(str(a).lower() for a in authors)
                metadata_text += " " + author_text
        
        metadata_lower = metadata_text.lower()
        
        # Count matches with different weights
        title_matches = sum(1 for keyword in self.keywords if keyword.lower() in title_lower)
        content_matches = sum(1 for keyword in self.keywords if keyword.lower() in content_lower)
        metadata_matches = sum(1 for keyword in self.keywords if keyword.lower() in metadata_lower)
        
        # Weighted score: title is most important, then content, then metadata
        weighted_matches = (title_matches * 2.0) + (content_matches * 1.0) + (metadata_matches * 0.5)
        
        # Normalize to 0-1 range (assuming 4+ weighted matches is very relevant)
        # This accounts for the 2x title weighting
        return min(1.0, weighted_matches / 4.0)
    
    def _score_source(self, article: Article) -> float:
        """Score based on source credibility."""
        return self.source_weights.get(article.source, 0.5)
    
    def _score_categories(self, article: Article) -> float:
        """
        Score based on relevant categories/tags (especially for arXiv).
        
        Returns:
            Score between 0.0 and 1.0
        """
        if not article.metadata:
            return 0.0
        
        categories = article.metadata.get("categories", [])
        if not categories:
            return 0.0
        
        # Check if any category matches relevant categories
        category_text = " ".join(str(c).lower() for c in categories)
        matches = sum(1 for rel_cat in self.relevant_categories if rel_cat.lower() in category_text)
        
        # If we have matches, give a boost (0.5-1.0 depending on number of matches)
        if matches > 0:
            return min(1.0, 0.5 + (matches * 0.25))
        
        return 0.0

