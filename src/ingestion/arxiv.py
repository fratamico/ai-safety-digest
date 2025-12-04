"""arXiv source module for fetching research papers."""

from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from urllib.parse import quote_plus
import feedparser
from .base import BaseSource, SourceError
from ..models import Article


class ArxivSource(BaseSource):
    """Fetches papers from arXiv based on search queries."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.search_queries = config.get("search_queries", [])
        self.max_results = config.get("max_results", 50)
        self.base_url = "http://export.arxiv.org/api/query"
        # Optional: filter by days back (None = no date filter)
        self.days_back = config.get("days_back", None)
    
    def fetch(self) -> List[Article]:
        """Fetch articles from arXiv."""
        articles = []
        
        for query in self.search_queries:
            try:
                # URL-encode the query to handle spaces and special characters
                encoded_query = quote_plus(query)
                url = f"{self.base_url}?search_query={encoded_query}&max_results={self.max_results}&sortBy=submittedDate&sortOrder=descending"
                feed = feedparser.parse(url)
                
                for entry in feed.entries:
                    try:
                        article = self._parse_entry(entry)
                        if article and self._is_within_date_range(article):
                            articles.append(article)
                    except Exception as e:
                        # Log error but continue processing
                        print(f"Error parsing arXiv entry: {e}")
                        continue
                        
            except Exception as e:
                raise SourceError(f"Failed to fetch from arXiv: {e}")
        
        return articles
    
    def _parse_entry(self, entry) -> Article:
        """Parse a feedparser entry into an Article."""
        # Extract date
        published = entry.get("published", "")
        date_str = published.split("T")[0] if published else datetime.now().isoformat()
        
        # Extract content (abstract)
        content = entry.get("summary", "").strip()
        
        # Extract metadata
        authors = [author.get("name", "") for author in entry.get("authors", [])]
        categories = [tag.get("term", "") for tag in entry.get("tags", [])]
        
        metadata = {
            "authors": authors,
            "categories": categories,
            "arxiv_id": entry.get("id", "").split("/")[-1],
        }
        
        return self.normalize_article(
            title=entry.get("title", "").strip(),
            url=entry.get("link", ""),
            date=date_str,
            content=content,
            metadata=metadata,
        )
    
    def _is_within_date_range(self, article: Article) -> bool:
        """
        Check if article is within the configured date range.
        
        Args:
            article: Article to check
            
        Returns:
            True if article is within range (or no date filter), False otherwise
        """
        if self.days_back is None:
            return True
        
        try:
            article_date = datetime.fromisoformat(article.date.split("T")[0])
            cutoff_date = datetime.now() - timedelta(days=self.days_back)
            return article_date >= cutoff_date
        except (ValueError, AttributeError):
            # If we can't parse the date, include it (better to be inclusive)
            return True

