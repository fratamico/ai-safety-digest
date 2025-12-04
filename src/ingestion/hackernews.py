"""Hacker News source module."""

from typing import List, Dict, Any
from datetime import datetime
import feedparser
from .base import BaseSource, SourceError
from ..models import Article


class HackerNewsSource(BaseSource):
    """Fetches stories from Hacker News using RSS feeds."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        # Support single feed type or list of feed types
        feed_type = config.get("feed_type", "front_page")
        if isinstance(feed_type, str):
            self.feed_types = [feed_type]
        else:
            self.feed_types = feed_type  # List of feed types
        self.max_items = config.get("max_items", 30)
        self.max_per_feed = config.get("max_per_feed", None)  # Max items per feed type
    
    def fetch(self) -> List[Article]:
        """Fetch articles from Hacker News."""
        articles = []
        
        # Hacker News RSS feeds
        feed_urls = {
            "front_page": "https://hnrss.org/frontpage",
            "best": "https://hnrss.org/best",
            "new": "https://hnrss.org/newest",
            "ask": "https://hnrss.org/ask",
            "show": "https://hnrss.org/show",
        }
        
        # Fetch from all configured feed types
        for feed_type in self.feed_types:
            feed_url = feed_urls.get(feed_type)
            if not feed_url:
                print(f"Warning: Unknown Hacker News feed type: {feed_type}")
                continue
            
            try:
                feed = feedparser.parse(feed_url)
                
                # Determine how many items to fetch from this feed
                limit = self.max_per_feed if self.max_per_feed else self.max_items
                
                for entry in feed.entries[:limit]:
                    try:
                        article = self._parse_entry(entry)
                        if article:
                            articles.append(article)
                    except Exception as e:
                        print(f"Error parsing Hacker News entry: {e}")
                        continue
                        
            except Exception as e:
                print(f"Warning: Failed to fetch Hacker News {feed_type}: {e}")
                continue
        
        return articles
    
    def _parse_entry(self, entry) -> Article:
        """Parse a Hacker News story into an Article."""
        # Extract date
        published = entry.get("published_parsed")
        if published:
            date_str = datetime(*published[:6]).isoformat()
        else:
            date_str = datetime.now().isoformat()
        
        # Extract content
        content = entry.get("summary", "") or entry.get("description", "")
        
        # Clean HTML if present
        if content:
            import re
            content = re.sub(r'<[^>]+>', '', content)
            content = content.strip()
        
        # Extract metadata
        # Hacker News RSS from hnrss.org includes useful metadata
        metadata = {}
        
        # Try to extract score from title or description
        title = entry.get("title", "")
        score = None
        if "points" in title.lower():
            import re
            score_match = re.search(r'(\d+)\s+points?', title.lower())
            if score_match:
                score = int(score_match.group(1))
                metadata["score"] = score
        
        # Extract comments count if available
        comments = None
        if "comments" in title.lower():
            import re
            comments_match = re.search(r'(\d+)\s+comments?', title.lower())
            if comments_match:
                comments = int(comments_match.group(1))
                metadata["comments"] = comments
        
        # Extract author if available
        author = entry.get("author", "")
        if author:
            metadata["author"] = author
        
        return self.normalize_article(
            title=title.strip(),
            url=entry.get("link", ""),
            date=date_str,
            content=content,
            metadata=metadata,
        )

