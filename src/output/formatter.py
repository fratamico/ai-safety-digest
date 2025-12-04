"""Output formatting for digest and scripts."""

from typing import List
from pathlib import Path
from datetime import datetime
from ..models import Article


class OutputFormatter:
    """Formats and writes output files (digest, scripts, etc.)."""
    
    def __init__(self, output_dir: str = "output"):
        """
        Initialize the formatter.
        
        Args:
            output_dir: Base output directory
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.scripts_dir = self.output_dir / "scripts"
        self.scripts_dir.mkdir(exist_ok=True)
        self.audio_dir = self.output_dir / "audio"
        self.audio_dir.mkdir(exist_ok=True)
    
    def write_digest(self, articles: List[Article], week_date: str = None) -> Path:
        """
        Write the weekly email digest.
        
        Args:
            articles: List of articles to include
            week_date: Optional date string for the week
            
        Returns:
            Path to written digest file
        """
        if not week_date:
            week_date = datetime.now().strftime("%Y-%m-%d")
        
        digest_path = self.output_dir / "digest.md"
        
        with open(digest_path, "w", encoding="utf-8") as f:
            f.write(f"# AI Safety & Red Teaming Digest\n\n")
            f.write(f"Week of {week_date}\n\n")
            f.write("---\n\n")
            
            for i, article in enumerate(articles, 1):
                f.write(f"## {i}. {article.title}\n\n")
                f.write(f"**Source:** {article.source}  \n")
                f.write(f"**Date:** {article.date}  \n")
                f.write(f"**Score:** {article.score:.2f}  \n\n")
                
                if article.email_summary:
                    f.write(f"{article.email_summary}\n\n")
                else:
                    f.write(f"{article.content[:300]}...\n\n")
                
                f.write(f"[Read more]({article.url})\n\n")
                f.write("---\n\n")
        
        return digest_path
    
    def write_script(self, script: str, filename: str = None) -> Path:
        """
        Write a podcast script to file.
        
        Args:
            script: Script text
            filename: Optional filename
            
        Returns:
            Path to written script file
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d")
            filename = f"podcast_script_{timestamp}.md"
        
        script_path = self.scripts_dir / filename
        
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(script)
        
        return script_path

