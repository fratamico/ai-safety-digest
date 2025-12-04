"""RSS feed source module."""

from typing import List, Dict, Any
from datetime import datetime
import feedparser
from .base import BaseSource, SourceError
from ..models import Article


class RSSSource(BaseSource):
    """Fetches articles from RSS feeds."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.feeds = config.get("feeds", [])
    
    def fetch(self) -> List[Article]:
        """Fetch articles from configured RSS feeds."""
        articles = []
        
        # Handle empty feeds list
        if not self.feeds:
            return articles
        
        for feed_url in self.feeds:
            try:
                feed = feedparser.parse(feed_url)
                
                for entry in feed.entries:
                    try:
                        article = self._parse_entry(entry, feed_url)
                        if article:
                            articles.append(article)
                    except Exception as e:
                        print(f"Error parsing RSS entry: {e}")
                        continue
                        
            except Exception as e:
                raise SourceError(f"Failed to fetch RSS feed {feed_url}: {e}")
        
        return articles
    
    def _parse_entry(self, entry, feed_url: str) -> Article:
        """Parse a feedparser entry into an Article."""
        # Extract date
        published = entry.get("published_parsed") or entry.get("updated_parsed")
        if published:
            date_str = datetime(*published[:6]).isoformat()
        else:
            date_str = datetime.now().isoformat()
        
        # Extract content - try multiple fields to get the most text
        content = ""
        
        # Try content field first (often has full article text)
        if hasattr(entry, "content") and entry.content:
            # Some feeds have multiple content entries, try to get the longest one
            content_entries = [c.get("value", "") for c in entry.content if c.get("value")]
            if content_entries:
                content = max(content_entries, key=len)
        
        # Fall back to summary/description if content field is empty
        if not content:
            content = entry.get("summary", "") or entry.get("description", "")
        
        # Some feeds put content in a different format
        if not content and hasattr(entry, "content"):
            if isinstance(entry.content, list) and len(entry.content) > 0:
                if isinstance(entry.content[0], dict):
                    content = entry.content[0].get("value", "")
        
        # Extract tags/categories if available
        tags = []
        if hasattr(entry, "tags") and entry.tags:
            tags = [tag.get("term", "") for tag in entry.tags if tag.get("term")]
        elif hasattr(entry, "category"):
            # Some feeds use category instead of tags
            if isinstance(entry.category, list):
                tags = [str(cat) for cat in entry.category]
            else:
                tags = [str(entry.category)]
        
        metadata = {
            "feed_url": feed_url,
            "author": entry.get("author", ""),
            "tags": tags,
        }
        
        return self.normalize_article(
            title=entry.get("title", "").strip(),
            url=entry.get("link", ""),
            date=date_str,
            content=content.strip(),
            metadata=metadata,
        )

