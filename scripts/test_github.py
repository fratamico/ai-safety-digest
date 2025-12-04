#!/usr/bin/env python3
"""Test script to verify GitHub token setup."""

import os
import sys
from dotenv import load_dotenv

# Load .env file if it exists
load_dotenv()

# Check for token
token = os.getenv("GITHUB_TOKEN")

if not token:
    print("❌ GitHub token not found!")
    print("\nPlease set GITHUB_TOKEN in your .env file:")
    print("  GITHUB_TOKEN=ghp_your_token_here")
    print("\nSee GITHUB_SETUP.md for instructions.")
    sys.exit(1)

print("✅ GitHub token found")
print(f"   Token: {token[:10]}...{token[-4:]}")
print("\nTesting GitHub API...\n")

try:
    from github import Github
    
    g = Github(token)
    
    # Test with a simple API call
    user = g.get_user()
    rate_limit = g.get_rate_limit()
    
    print("✅ GitHub API is working!")
    print(f"   Authenticated as: {user.login}")
    print(f"   Rate limit remaining: {rate_limit.core.remaining}/{rate_limit.core.limit}")
    print(f"   Rate limit resets at: {rate_limit.core.reset}")
    
    # Test fetching a repo
    repo = g.get_repo("EleutherAI/lm-evaluation-harness")
    releases = list(repo.get_releases()[:1])
    
    if releases:
        print(f"\n✅ Successfully fetched from GitHub!")
        print(f"   Test repo: EleutherAI/lm-evaluation-harness")
        print(f"   Latest release: {releases[0].tag_name}")
    
    print("\n🎉 GitHub token is working!")
    print("\nNext step: Uncomment GitHub section in config/sources.yaml")
    
except ImportError:
    print("❌ PyGithub library not installed")
    print("   Run: pip install PyGithub")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error: {e}")
    print("\nPlease check:")
    print("  1. Your GITHUB_TOKEN is correct")
    print("  2. Token has 'public_repo' scope")
    print("  3. Token hasn't expired")
    sys.exit(1)

