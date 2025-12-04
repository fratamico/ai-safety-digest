"""Article ranking and filtering with hybrid heuristic + LLM approach."""

from typing import List, Dict, Any
from ..models import Article
from .prefilter import PreFilter
from .llm_judge import LLMJudge


class ArticleRanker:
    """Ranks and filters articles using cheap heuristics + LLM judging."""
    
    def __init__(self, config: dict = None):
        """
        Initialize the ranker.
        
        Args:
            config: Configuration dictionary with filtering settings
        """
        self.config = config or {}
        self.prefilter = PreFilter(self.config)
        
        # LLM judge config
        llm_config = self.config.get("llm_judge", {})
        self.llm_judge = LLMJudge(llm_config)
        
        # Final ranking config
        self.max_articles = self.config.get("max_articles", 50)
        self.diversity_max_per_repo = self.config.get("diversity_max_per_repo", 2)
        self.diversity_max_per_source = self.config.get("diversity_max_per_source", 15)
    
    def rank_and_filter(self, articles: List[Article]) -> List[Article]:
        """
        Hybrid ranking: cheap pre-filter + LLM judging + final ranking.
        
        Args:
            articles: List of all articles to process
            
        Returns:
            Filtered and ranked list of articles
        """
        if not articles:
            return []
        
        print(f"  Starting with {len(articles)} articles")
        
        # Step 1: Cheap heuristic pre-filter (reduces to ~40-80 candidates)
        print("  Applying cheap heuristic pre-filter...")
        prefiltered = self.prefilter.filter(articles)
        print(f"  After pre-filter: {len(prefiltered)} articles")
        
        if not prefiltered:
            return []
        
        # Step 2: LLM judging (only on pre-filtered candidates)
        print("  Judging articles with LLM...")
        judged = self.llm_judge.judge(prefiltered)
        
        # Step 3: Compute final scores
        print("  Computing final scores...")
        for article in judged:
            article.score = self._compute_final_score(article)
        
        # Step 4: Sort by final score
        judged.sort(key=lambda x: x.score, reverse=True)
        
        # Step 5: Apply diversity constraints
        print("  Applying diversity constraints...")
        final = self._apply_diversity(judged)
        
        # Step 6: Limit to max articles
        return final[:self.max_articles]
    
    def _compute_final_score(self, article: Article) -> float:
        """
        Compute final score combining LLM and heuristic scores.
        
        Formula:
        final_score = 0.6 * llm_score + 0.2 * recency_score + 0.2 * social_score
        """
        # Get LLM score
        llm_score = 0.5  # Default if not available
        if article.metadata and 'llm_scores' in article.metadata:
            llm_score = article.metadata['llm_scores'].get('llm_score', 0.5)
        
        # Get heuristic scores
        prefilter_scores = article.metadata.get('prefilter_scores', {}) if article.metadata else {}
        recency_score = prefilter_scores.get('recency_score', 0.0)
        social_score = prefilter_scores.get('social_score', 0.0)
        
        # Combine: 60% LLM, 20% recency, 20% social
        final = (0.6 * llm_score) + (0.2 * recency_score) + (0.2 * social_score)
        
        return min(1.0, max(0.0, final))
    
    def _apply_diversity(self, articles: List[Article]) -> List[Article]:
        """
        Apply diversity constraints to avoid too many items from same source/repo.
        
        Args:
            articles: Sorted list of articles (highest score first)
            
        Returns:
            Articles with diversity constraints applied
        """
        selected = []
        repo_counts = {}  # Track items per repo
        source_counts = {}  # Track items per source
        
        for article in articles:
            # Extract repo from GitHub URLs
            repo = None
            if article.source == "github" and "github.com" in article.url:
                try:
                    # Extract owner/repo from URL
                    parts = article.url.split("github.com/")[1].split("/")
                    if len(parts) >= 2:
                        repo = f"{parts[0]}/{parts[1]}"
                except:
                    pass
            
            # Check diversity constraints
            repo_count = repo_counts.get(repo, 0) if repo else 0
            source_count = source_counts.get(article.source, 0)
            
            # Apply limits
            if repo and repo_count >= self.diversity_max_per_repo:
                continue  # Skip: too many from this repo
            
            if source_count >= self.diversity_max_per_source:
                continue  # Skip: too many from this source
            
            # Add to selected
            selected.append(article)
            if repo:
                repo_counts[repo] = repo_count + 1
            source_counts[article.source] = source_count + 1
        
        return selected

