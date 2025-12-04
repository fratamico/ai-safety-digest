"""News source module for fetching from news APIs."""

from typing import List, Dict, Any
from datetime import datetime
import os
import urllib.request
import urllib.parse
import feedparser
from .base import BaseSource, SourceError
from ..models import Article


class NewsSource(BaseSource):
    """Fetches news articles from news APIs (e.g., NewsAPI, Google News RSS)."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.api_key = config.get("api_key") or os.getenv("NEWS_API_KEY")
        self.queries = config.get("queries", [])
        self.api_type = config.get("api_type", "google_news")  # google_news, newsapi
        self.max_articles = config.get("max_articles", 50)  # Max articles per query
    
    def fetch(self) -> List[Article]:
        """Fetch articles from news APIs."""
        articles = []
        
        if not self.queries:
            return articles
        
        if self.api_type == "google_news":
            return self._fetch_google_news()
        elif self.api_type == "newsapi":
            return self._fetch_newsapi()
        else:
            raise SourceError(f"Unknown news API type: {self.api_type}")
    
    def _fetch_google_news(self) -> List[Article]:
        """Fetch from Google News RSS (free, no API key needed)."""
        articles = []
        
        for query in self.queries:
            try:
                # Google News RSS format
                # URL encode the query
                encoded_query = urllib.parse.quote_plus(query)
                feed_url = f"https://news.google.com/rss/search?q={encoded_query}&hl=en-US&gl=US&ceid=US:en"
                
                feed = feedparser.parse(feed_url)
                
                for entry in feed.entries[:self.max_articles]:
                    try:
                        article = self._parse_google_news_entry(entry, query)
                        if article:
                            articles.append(article)
                    except Exception as e:
                        print(f"Error parsing Google News entry for '{query}': {e}")
                        continue
                        
            except Exception as e:
                print(f"Warning: Failed to fetch Google News for '{query}': {e}")
                continue
        
        return articles
    
    def _fetch_newsapi(self) -> List[Article]:
        """Fetch from NewsAPI (requires API key)."""
        articles = []
        
        if not self.api_key:
            print("Warning: NewsAPI key not configured. Skipping NewsAPI.")
            return articles
        
        # TODO: Implement NewsAPI integration
        # NewsAPI requires: https://newsapi.org/docs/endpoints/everything
        # Would use requests library to call their API
        
        return articles
    
    def _parse_google_news_entry(self, entry, query: str) -> Article:
        """Parse a Google News RSS entry into an Article."""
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
        
        # Extract source from title (Google News format: "Title - Source")
        title = entry.get("title", "")
        source_name = ""
        if " - " in title:
            parts = title.rsplit(" - ", 1)
            if len(parts) == 2:
                title = parts[0].strip()
                source_name = parts[1].strip()
        
        metadata = {
            "query": query,
            "source_name": source_name,
            "author": entry.get("author", ""),
        }
        
        return self.normalize_article(
            title=title.strip(),
            url=entry.get("link", ""),
            date=date_str,
            content=content,
            metadata=metadata,
        )

