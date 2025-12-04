"""Data models for the digest pipeline."""

from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Any, Optional


@dataclass
class Article:
    """Standard article schema for all ingested content."""
    id: str
    title: str
    url: str
    date: str  # ISO format date string
    source: str  # e.g., "arxiv", "anthropic", "news"
    content: str  # abstract or article text
    metadata: Dict[str, Any]
    
    # Optional fields added during processing
    score: Optional[float] = None
    email_summary: Optional[str] = None
    podcast_script: Optional[str] = None
    audio_path: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "title": self.title,
            "url": self.url,
            "date": self.date,
            "source": self.source,
            "content": self.content,
            "metadata": self.metadata,
            "score": self.score,
            "email_summary": self.email_summary,
            "podcast_script": self.podcast_script,
            "audio_path": self.audio_path,
        }

