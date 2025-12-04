"""GitHub repository source module."""

from typing import List, Dict, Any, Optional
from datetime import datetime
import os
from .base import BaseSource, SourceError
from ..models import Article

try:
    from github import Github
    GITHUB_AVAILABLE = True
except ImportError:
    GITHUB_AVAILABLE = False


class GitHubSource(BaseSource):
    """Fetches releases, issues, or discussions from GitHub repositories."""
    
    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.repos = config.get("repos", [])
        # Get token from config or environment variable
        self.token = config.get("github_token") or os.getenv("GITHUB_TOKEN")
        self.fetch_type = config.get("fetch_type", "releases")  # releases, issues, discussions
        self.max_items = config.get("max_items", 20)  # Max items per repo
        
        if not GITHUB_AVAILABLE:
            raise SourceError("PyGithub library not installed. Install with: pip install PyGithub")
        
        # Initialize GitHub client (token optional for public repos, but recommended for rate limits)
        if self.token:
            self.github = Github(self.token)
        else:
            self.github = Github()  # Unauthenticated (lower rate limits)
    
    def fetch(self) -> List[Article]:
        """Fetch articles from GitHub repositories."""
        articles = []
        
        if not self.repos:
            return articles
        
        for repo_name in self.repos:
            try:
                repo = self.github.get_repo(repo_name)
                
                # Get items based on fetch_type
                if self.fetch_type == "releases":
                    items_iter = repo.get_releases()
                elif self.fetch_type == "issues":
                    items_iter = repo.get_issues(state="open", sort="updated")
                elif self.fetch_type == "discussions":
                    # Discussions API is newer, might not be available for all repos
                    try:
                        items_iter = repo.get_discussions()
                    except Exception:
                        # Fallback if discussions not available
                        items_iter = []
                else:
                    raise SourceError(f"Unknown fetch_type: {self.fetch_type}")
                
                # Convert to list and limit
                if items_iter:
                    items = list(items_iter)[:self.max_items]
                else:
                    items = []
                
                for item in items:
                    try:
                        article = self._parse_item(item, repo_name)
                        if article:
                            articles.append(article)
                    except Exception as e:
                        print(f"Error parsing GitHub item from {repo_name}: {e}")
                        continue
                        
            except Exception as e:
                # Log error but continue with other repos
                print(f"Warning: Failed to fetch from GitHub repo {repo_name}: {e}")
                continue
        
        return articles
    
    def _parse_item(self, item, repo: str) -> Optional[Article]:
        """Parse a GitHub release/issue/discussion into an Article."""
        if self.fetch_type == "releases":
            return self._parse_release(item, repo)
        elif self.fetch_type == "issues":
            return self._parse_issue(item, repo)
        elif self.fetch_type == "discussions":
            return self._parse_discussion(item, repo)
        return None
    
    def _parse_release(self, release, repo: str) -> Article:
        """Parse a GitHub release into an Article."""
        # Extract date
        published_at = release.published_at or release.created_at
        date_str = published_at.isoformat() if published_at else datetime.now().isoformat()
        
        # Content is the release body
        content = release.body or ""
        
        # Build URL
        url = release.html_url
        
        # Metadata
        metadata = {
            "repo": repo,
            "tag": release.tag_name,
            "is_prerelease": release.prerelease,
            "is_draft": release.draft,
            "author": release.author.login if release.author else None,
        }
        
        return self.normalize_article(
            title=f"{repo}: {release.title or release.tag_name}",
            url=url,
            date=date_str,
            content=content,
            metadata=metadata,
        )
    
    def _parse_issue(self, issue, repo: str) -> Article:
        """Parse a GitHub issue into an Article."""
        # Skip pull requests (they're also issues in GitHub API)
        if issue.pull_request:
            return None
        
        # Extract date
        date_str = issue.updated_at.isoformat() if issue.updated_at else datetime.now().isoformat()
        
        # Content is the issue body
        content = issue.body or ""
        
        # Build URL
        url = issue.html_url
        
        # Metadata
        metadata = {
            "repo": repo,
            "number": issue.number,
            "state": issue.state,
            "labels": [label.name for label in issue.labels],
            "author": issue.user.login if issue.user else None,
        }
        
        return self.normalize_article(
            title=f"{repo} #{issue.number}: {issue.title}",
            url=url,
            date=date_str,
            content=content,
            metadata=metadata,
        )
    
    def _parse_discussion(self, discussion, repo: str) -> Article:
        """Parse a GitHub discussion into an Article."""
        # Extract date
        date_str = discussion.updated_at.isoformat() if discussion.updated_at else datetime.now().isoformat()
        
        # Content is the discussion body
        content = discussion.body or ""
        
        # Build URL
        url = discussion.html_url
        
        # Metadata
        metadata = {
            "repo": repo,
            "number": discussion.number,
            "category": discussion.category.name if discussion.category else None,
            "author": discussion.user.login if discussion.user else None,
        }
        
        return self.normalize_article(
            title=f"{repo} Discussion #{discussion.number}: {discussion.title}",
            url=url,
            date=date_str,
            content=content,
            metadata=metadata,
        )

