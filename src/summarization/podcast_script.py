"""Podcast script generation."""

from typing import List
from ..models import Article


class PodcastScriptGenerator:
    """Generates longer, narrative-style scripts for podcast episodes."""
    
    def __init__(self, config: dict = None):
        """
        Initialize the podcast script generator.
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or {}
        self.use_llm = self.config.get("use_llm", False)
        self.llm_provider = self.config.get("llm_provider", "openai")
    
    def generate_script(self, article: Article) -> str:
        """
        Generate a podcast script segment for an article.
        
        Args:
            article: Article to create script for
            
        Returns:
            Podcast script text (3-5 sentences, more narrative)
        """
        if self.use_llm:
            return self._llm_generate(article)
        else:
            return self._template_generate(article)
    
    def _template_generate(self, article: Article) -> str:
        """Generate script using template (fallback)."""
        script = f"Today we're looking at {article.title}. "
        script += f"This comes from {article.source}. "
        script += f"{article.content[:300]}... "
        script += f"You can read more at {article.url}."
        
        return script
    
    def _llm_generate(self, article: Article) -> str:
        """Generate script using LLM (to be implemented)."""
        # TODO: Implement LLM-based script generation
        # This would create more narrative, engaging content
        return self._template_generate(article)
    
    def generate_full_episode(self, articles: List[Article]) -> str:
        """
        Generate a full podcast episode script from multiple articles.
        
        Args:
            articles: List of articles to include
            
        Returns:
            Full episode script with intro, segments, and outro
        """
        intro = "Welcome to the AI Safety and Red Teaming Digest. "
        intro += f"This week we have {len(articles)} stories to cover.\n\n"
        
        segments = []
        for i, article in enumerate(articles, 1):
            segment = f"Story {i}: {self.generate_script(article)}\n"
            segments.append(segment)
        
        outro = "\nThat's all for this week's digest. "
        outro += "Stay safe, and keep building responsibly."
        
        return intro + "\n".join(segments) + outro

