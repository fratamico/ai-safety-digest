"""Reddit RSS source module - alternative approach using RSS feeds."""

from typing import List, Dict, Any
from datetime import datetime
import feedparser
from .base import BaseSource, SourceError
from ..models import Article


class RedditRSSSource(BaseSource):
    """Fetches posts from Reddit using RSS feeds (no OAuth needed, but may be rate-limited)."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.subreddits = config.get("subreddits", [])
        self.max_posts = config.get("max_posts", 25)
        self.sort = config.get("sort", "hot")  # hot, new, top
    
    def fetch(self) -> List[Article]:
        """Fetch articles from Reddit subreddits using RSS."""
        articles = []
        
        if not self.subreddits:
            return articles
        
        for subreddit in self.subreddits:
            try:
                subreddit_clean = subreddit.replace("r/", "").replace("/", "")
                
                # Try different RSS feed formats
                feed_urls = [
                    f"https://www.reddit.com/r/{subreddit_clean}/{self.sort}.rss",
                    f"https://old.reddit.com/r/{subreddit_clean}/{self.sort}.rss",
                    f"https://www.reddit.com/r/{subreddit_clean}/{self.sort}.json?limit={self.max_posts}",
                ]
                
                feed = None
                for feed_url in feed_urls:
                    try:
                        feed = feedparser.parse(feed_url)
                        if feed.entries:
                            break
                    except:
                        continue
                
                if not feed or not feed.entries:
                    print(f"Warning: Could not fetch r/{subreddit_clean} via RSS")
                    continue
                
                for entry in feed.entries[:self.max_posts]:
                    try:
                        article = self._parse_entry(entry, subreddit_clean)
                        if article:
                            articles.append(article)
                    except Exception as e:
                        print(f"Error parsing Reddit entry from r/{subreddit_clean}: {e}")
                        continue
                        
            except Exception as e:
                print(f"Warning: Failed to fetch from Reddit r/{subreddit}: {e}")
                continue
        
        return articles
    
    def _parse_entry(self, entry, subreddit: str) -> Article:
        """Parse a Reddit RSS entry into an Article."""
        published = entry.get("published_parsed")
        if published:
            date_str = datetime(*published[:6]).isoformat()
        else:
            date_str = datetime.now().isoformat()
        
        content = entry.get("summary", "") or entry.get("description", "")
        if content:
            import re
            content = re.sub(r'<[^>]+>', '', content)
            content = content.strip()
        
        title = entry.get("title", "")
        # Remove score from title if present
        import re
        title = re.sub(r'\s*\(\d+\s+points?\)', '', title)
        
        metadata = {
            "subreddit": subreddit,
            "author": entry.get("author", ""),
        }
        
        return self.normalize_article(
            title=title.strip(),
            url=entry.get("link", ""),
            date=date_str,
            content=content,
            metadata=metadata,
        )

