"""Base class for all source modules."""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
from ..models import Article


class SourceError(Exception):
    """Custom exception for source-related errors."""
    pass


class BaseSource(ABC):
    """Abstract base class for all content sources."""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize the source with configuration.
        
        Args:
            config: Source-specific configuration dictionary
        """
        self.config = config
        self.source_name = self.__class__.__name__.replace("Source", "").lower()
    
    @abstractmethod
    def fetch(self) -> List[Article]:
        """
        Fetch articles from this source.
        
        Returns:
            List of Article objects
            
        Raises:
            SourceError: If fetching fails
        """
        pass
    
    def normalize_article(
        self,
        title: str,
        url: str,
        date: str,
        content: str,
        metadata: Dict[str, Any] = None,
    ) -> Article:
        """
        Create a normalized Article object.
        
        Args:
            title: Article title
            url: Article URL
            date: Publication date (ISO format string)
            content: Article content/abstract
            metadata: Additional metadata
            
        Returns:
            Normalized Article object
        """
        article_id = self._generate_id(url, title)
        return Article(
            id=article_id,
            title=title,
            url=url,
            date=date,
            source=self.source_name,
            content=content,
            metadata=metadata or {},
        )
    
    def _generate_id(self, url: str, title: str) -> str:
        """Generate a unique ID for an article."""
        import hashlib
        combined = f"{url}:{title}"
        return hashlib.md5(combined.encode()).hexdigest()

