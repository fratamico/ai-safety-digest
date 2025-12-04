"""Reddit source module for fetching posts from subreddits."""

from typing import List, Dict, Any
from datetime import datetime
import urllib.request
import json
import os
from .base import BaseSource, SourceError
from ..models import Article

try:
    import praw
    PRAW_AVAILABLE = True
except ImportError:
    PRAW_AVAILABLE = False


class RedditSource(BaseSource):
    """Fetches posts from Reddit subreddits using JSON API."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.subreddits = config.get("subreddits", [])
        self.max_posts = config.get("max_posts", 25)  # Max posts per subreddit
        self.sort = config.get("sort", "hot")  # hot, new, top, rising
        self.use_praw = config.get("use_praw", False)  # Use praw library if available
        
        # Initialize praw if configured
        if self.use_praw and PRAW_AVAILABLE:
            client_id = config.get("client_id") or os.getenv("REDDIT_CLIENT_ID")
            client_secret = config.get("client_secret") or os.getenv("REDDIT_CLIENT_SECRET")
            user_agent = config.get("user_agent", "AI-Safety-Digest/1.0")
            
            if client_id and client_secret:
                self.reddit = praw.Reddit(
                    client_id=client_id,
                    client_secret=client_secret,
                    user_agent=user_agent
                )
            else:
                print("Warning: Reddit praw configured but missing client_id/client_secret")
                self.use_praw = False
        else:
            self.reddit = None
    
    def fetch(self) -> List[Article]:
        """Fetch articles from Reddit subreddits."""
        articles = []
        
        if not self.subreddits:
            return articles
        
        # Use praw if available and configured
        if self.use_praw and self.reddit:
            return self._fetch_with_praw()
        
        # Fallback to JSON API (may be blocked by Reddit)
        for subreddit in self.subreddits:
            try:
                subreddit_clean = subreddit.replace("r/", "").replace("/", "")
                api_url = f"https://www.reddit.com/r/{subreddit_clean}/{self.sort}.json?limit={self.max_posts}"
                
                req = urllib.request.Request(api_url)
                req.add_header('User-Agent', 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36')
                req.add_header('Accept', 'application/json')
                
                with urllib.request.urlopen(req) as response:
                    data = json.loads(response.read().decode())
                
                posts = data.get("data", {}).get("children", [])
                
                for post_data in posts:
                    try:
                        post = post_data.get("data", {})
                        article = self._parse_post(post, subreddit_clean)
                        if article:
                            articles.append(article)
                    except Exception as e:
                        print(f"Error parsing Reddit post from r/{subreddit_clean}: {e}")
                        continue
                        
            except Exception as e:
                # Reddit often blocks automated requests - this is expected
                # Reddit now requires approval for OAuth apps, so this may not work
                print(f"Warning: Reddit r/{subreddit} unavailable. Reddit now requires app approval for OAuth.")
                print(f"  Reddit is optional - pipeline will continue without it.")
                continue
        
        return articles
    
    def _fetch_with_praw(self) -> List[Article]:
        """Fetch using praw library (requires OAuth credentials)."""
        articles = []
        
        for subreddit_name in self.subreddits:
            try:
                subreddit_clean = subreddit_name.replace("r/", "").replace("/", "")
                subreddit = self.reddit.subreddit(subreddit_clean)
                
                # Get posts based on sort type
                if self.sort == "hot":
                    posts = subreddit.hot(limit=self.max_posts)
                elif self.sort == "new":
                    posts = subreddit.new(limit=self.max_posts)
                elif self.sort == "top":
                    posts = subreddit.top(limit=self.max_posts, time_filter="day")
                elif self.sort == "rising":
                    posts = subreddit.rising(limit=self.max_posts)
                else:
                    posts = subreddit.hot(limit=self.max_posts)
                
                for post in posts:
                    try:
                        article = self._parse_praw_post(post, subreddit_clean)
                        if article:
                            articles.append(article)
                    except Exception as e:
                        print(f"Error parsing Reddit post from r/{subreddit_clean}: {e}")
                        continue
                        
            except Exception as e:
                print(f"Warning: Failed to fetch from Reddit r/{subreddit_name}: {e}")
                continue
        
        return articles
    
    def _parse_praw_post(self, post, subreddit: str) -> Article:
        """Parse a praw Reddit post into an Article."""
        date_str = datetime.fromtimestamp(post.created_utc).isoformat()
        
        content = post.selftext or f"Link post: {post.url}"
        if len(content) > 2000:
            content = content[:2000] + "..."
        
        metadata = {
            "subreddit": subreddit,
            "author": str(post.author) if post.author else "",
            "score": post.score,
            "num_comments": post.num_comments,
            "link_flair_text": post.link_flair_text or "",
            "is_self": post.is_self,
        }
        
        return self.normalize_article(
            title=post.title.strip(),
            url=f"https://www.reddit.com{post.permalink}",
            date=date_str,
            content=content,
            metadata=metadata,
        )
    
    def _parse_post(self, post: Dict[str, Any], subreddit: str) -> Article:
        """Parse a Reddit post into an Article."""
        # Extract date (Reddit uses Unix timestamp)
        created_utc = post.get("created_utc", 0)
        if created_utc:
            date_str = datetime.fromtimestamp(created_utc).isoformat()
        else:
            date_str = datetime.now().isoformat()
        
        # Extract content (selftext for text posts, or URL for link posts)
        content = post.get("selftext", "")
        if not content:
            # For link posts, use the URL as context
            url = post.get("url", "")
            content = f"Link post: {url}"
        
        # Truncate very long content
        if len(content) > 2000:
            content = content[:2000] + "..."
        
        # Extract metadata
        title = post.get("title", "")
        score = post.get("score", 0)
        author = post.get("author", "")
        num_comments = post.get("num_comments", 0)
        url = f"https://www.reddit.com{post.get('permalink', '')}"
        
        metadata = {
            "subreddit": subreddit,
            "author": author,
            "score": score,
            "num_comments": num_comments,
            "link_flair_text": post.get("link_flair_text", ""),
            "is_self": post.get("is_self", False),
        }
        
        return self.normalize_article(
            title=title.strip(),
            url=url,
            date=date_str,
            content=content,
            metadata=metadata,
        )

