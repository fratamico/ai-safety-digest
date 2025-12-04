"""Main pipeline orchestrator."""

from typing import List, Dict, Any
from pathlib import Path
import yaml
from datetime import datetime
import os

# Try to load environment variables from .env file if python-dotenv is available
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # .env file is optional

from .models import Article
from .ingestion import BaseSource, ArxivSource, RSSSource, GitHubSource, NewsSource, RedditSource, HackerNewsSource
from .filtering import ArticleRanker
from .summarization import EmailSummarizer, PodcastScriptGenerator
from .audio import AudioGenerator
from .output import OutputFormatter
from .storage import HistoryStore
from .notifications import EmailSender


class DigestPipeline:
    """Main pipeline for generating the weekly digest and podcast."""
    
    def __init__(self, config_path: str = "config/config.yaml"):
        """
        Initialize the pipeline with configuration.
        
        Args:
            config_path: Path to main configuration file
        """
        self.config = self._load_config(config_path)
        self.sources = self._initialize_sources()
        self.ranker = ArticleRanker(self.config.get("filtering", {}))
        self.email_summarizer = EmailSummarizer(self.config.get("summarization", {}))
        self.podcast_generator = PodcastScriptGenerator(self.config.get("summarization", {}))
        self.audio_generator = AudioGenerator(self.config.get("audio", {}))
        self.formatter = OutputFormatter(self.config.get("output_dir", "output"))
        self.history_store = HistoryStore(self.config.get("storage", {}))
        self.email_sender = EmailSender(self.config.get("email", {}))
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """Load configuration from YAML file."""
        config_file = Path(config_path)
        if not config_file.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")
        
        with open(config_file, "r") as f:
            config = yaml.safe_load(f)
        
        # Load sources configuration
        sources_path = Path("config/sources.yaml")
        if sources_path.exists():
            with open(sources_path, "r") as f:
                sources_config = yaml.safe_load(f)
                config["sources"] = sources_config
        
        return config
    
    def _initialize_sources(self) -> List[BaseSource]:
        """Initialize all configured sources."""
        sources = []
        sources_config = self.config.get("sources", {})
        
        # Initialize each source type
        if "arxiv" in sources_config:
            sources.append(ArxivSource(sources_config["arxiv"]))
        
        if "rss" in sources_config and sources_config["rss"].get("feeds"):
            sources.append(RSSSource(sources_config["rss"]))
        
        if "github" in sources_config and sources_config["github"].get("repos"):
            sources.append(GitHubSource(sources_config["github"]))
        
        if "news" in sources_config:
            sources.append(NewsSource(sources_config["news"]))
        
        if "reddit" in sources_config and sources_config["reddit"].get("subreddits"):
            sources.append(RedditSource(sources_config["reddit"]))
        
        if "hackernews" in sources_config:
            sources.append(HackerNewsSource(sources_config["hackernews"]))
        
        return sources
    
    def run(self) -> Dict[str, Any]:
        """
        Run the full pipeline.
        
        Returns:
            Dictionary with paths to generated outputs
        """
        run_started_at = datetime.utcnow()
        print("Starting digest pipeline...")
        
        # Step 1: Ingestion
        print("Fetching articles from sources...")
        all_articles = []
        for source in self.sources:
            try:
                articles = source.fetch()
                all_articles.extend(articles)
                print(f"  Fetched {len(articles)} articles from {source.source_name}")
            except Exception as e:
                print(f"  Error fetching from {source.source_name}: {e}")
        
        print(f"Total articles fetched: {len(all_articles)}")
        
        # Step 2: Filtering & Ranking
        print("Filtering and ranking articles...")
        ranked_articles = self.ranker.rank_and_filter(all_articles)
        print(f"Articles after filtering: {len(ranked_articles)}")

        # Step 2b: Persist run history
        try:
            self.history_store.record_run(run_started_at, all_articles, ranked_articles)
            print("Recorded run history to storage.")
        except Exception as e:
            print(f"Warning: Failed to record history: {e}")
        
        # Step 3: Summarization
        print("Generating summaries...")
        for article in ranked_articles:
            article.email_summary = self.email_summarizer.summarize(article)
            article.podcast_script = self.podcast_generator.generate_script(article)
        
        # Step 4: Generate podcast script
        print("Generating full podcast script...")
        full_script = self.podcast_generator.generate_full_episode(ranked_articles)
        script_path = self.formatter.write_script(full_script)
        
        # Step 5: Generate audio (optional)
        audio_path = None
        if self.config.get("audio", {}).get("enabled", False):
            print("Generating audio...")
            audio_path = self.audio_generator.generate(full_script)
        
        # Step 6: Write digest
        print("Writing digest...")
        digest_path = self.formatter.write_digest(ranked_articles)

        # Step 7: Send digest email (optional)
        subject_suffix = f"Week of {datetime.utcnow().date().isoformat()}"
        try:
            with open(digest_path, "r", encoding="utf-8") as f:
                digest_body = f.read()
            self.email_sender.send_digest(subject_suffix, digest_body)
        except Exception as e:
            print(f"Warning: Failed to send digest email: {e}")
        
        print(f"\nPipeline complete!")
        print(f"  Digest: {digest_path}")
        print(f"  Script: {script_path}")
        if audio_path:
            print(f"  Audio: {audio_path}")
        
        return {
            "digest": str(digest_path),
            "script": str(script_path),
            "audio": str(audio_path) if audio_path else None,
            "articles_count": len(ranked_articles),
        }

