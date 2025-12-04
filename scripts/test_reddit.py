#!/usr/bin/env python3
"""Test script to verify Reddit OAuth setup."""

import os
import sys
from dotenv import load_dotenv

# Load .env file if it exists
load_dotenv()

# Check for credentials
client_id = os.getenv("REDDIT_CLIENT_ID")
client_secret = os.getenv("REDDIT_CLIENT_SECRET")

if not client_id or not client_secret:
    print("❌ Reddit credentials not found!")
    print("\nPlease set environment variables:")
    print("  REDDIT_CLIENT_ID=your_client_id")
    print("  REDDIT_CLIENT_SECRET=your_client_secret")
    print("\nOr create a .env file with these values.")
    print("\nSee REDDIT_SETUP.md for instructions.")
    sys.exit(1)

print("✅ Reddit credentials found")
print(f"   Client ID: {client_id[:10]}...")
print(f"   Client Secret: {'*' * len(client_secret)}")
print("\nTesting Reddit connection...\n")

try:
    import praw
    
    reddit = praw.Reddit(
        client_id=client_id,
        client_secret=client_secret,
        user_agent="AI-Safety-Digest/1.0"
    )
    
    # Test with a simple subreddit
    subreddit = reddit.subreddit("MachineLearning")
    post = next(subreddit.hot(limit=1))
    
    print("✅ Reddit OAuth is working!")
    print(f"\nTest post from r/MachineLearning:")
    print(f"  Title: {post.title[:60]}...")
    print(f"  Score: {post.score}")
    print(f"  Author: {post.author}")
    print(f"\n🎉 Reddit is ready to use!")
    print("\nNext step: Set 'use_praw: true' in config/sources.yaml")
    
except ImportError:
    print("❌ praw library not installed")
    print("   Run: pip install praw")
    sys.exit(1)
except Exception as e:
    print(f"❌ Error connecting to Reddit: {e}")
    print("\nPlease check:")
    print("  1. Your REDDIT_CLIENT_ID is correct")
    print("  2. Your REDDIT_CLIENT_SECRET is correct")
    print("  3. You created a 'script' type app (not web app)")
    sys.exit(1)

