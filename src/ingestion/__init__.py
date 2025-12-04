"""Ingestion layer for pulling content from various sources."""

from .base import BaseSource, SourceError
from .arxiv import ArxivSource
from .rss import RSSSource
from .github import GitHubSource
from .news import NewsSource
from .reddit import RedditSource
from .hackernews import HackerNewsSource

__all__ = [
    "BaseSource",
    "SourceError",
    "ArxivSource",
    "RSSSource",
    "GitHubSource",
    "NewsSource",
    "RedditSource",
    "HackerNewsSource",
]

