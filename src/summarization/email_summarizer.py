"""Email digest summarization."""

from typing import List
from ..models import Article


class EmailSummarizer:
    """Generates short summaries for email digest."""
    
    def __init__(self, config: dict = None):
        """
        Initialize the email summarizer.
        
        Args:
            config: Configuration dictionary (may include LLM API keys, etc.)
        """
        self.config = config or {}
        self.use_llm = self.config.get("use_llm", False)
        self.llm_provider = self.config.get("llm_provider", "openai")
    
    def summarize(self, article: Article) -> str:
        """
        Generate a short email summary for an article.
        
        Args:
            article: Article to summarize
            
        Returns:
            Short summary text (2-3 sentences)
        """
        if self.use_llm:
            return self._llm_summarize(article)
        else:
            return self._extract_summary(article)
    
    def _extract_summary(self, article: Article) -> str:
        """Extract or generate a simple summary from content."""
        # Simple extraction: use first few sentences of content
        sentences = article.content.split(". ")
        if len(sentences) >= 2:
            summary = ". ".join(sentences[:2]) + "."
        else:
            summary = article.content[:200] + "..."
        
        return summary.strip()
    
    def _llm_summarize(self, article: Article) -> str:
        """Generate summary using LLM (to be implemented)."""
        # TODO: Implement LLM-based summarization
        # This would use OpenAI, Anthropic, or similar API
        return self._extract_summary(article)

