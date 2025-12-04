# Security Checklist

Before pushing this repository to GitHub or making it public, verify the following security measures are in place.

## Protected Files

The following files are in `.gitignore` and will not be committed:

- `.env` - Contains all API keys, passwords, and sensitive credentials
- `data/history.db` - SQLite database containing article content
- `venv/` - Virtual environment directory
- `__pycache__/` - Python bytecode cache
- `output/digest.md` - Generated digest files
- `output/scripts/*.md` - Generated podcast scripts

## Verification Steps

### 1. Verify `.env` is Not Tracked

```bash
git status
# Should NOT show .env in the list
```

### 2. Verify `data/history.db` is Not Tracked

```bash
git status
# Should NOT show data/history.db
```

### 3. Check for Hardcoded Secrets

```bash
grep -r "sk-or-\|ghp_\|password.*=" config/
# Should return nothing (or only comments)
```

### 4. Check Git History

```bash
git log --all --full-history -- .env
# Should return nothing
```

## Required Environment Variables

All secrets are loaded from the `.env` file (never committed):

- `OPENROUTER_API_KEY` - For LLM judging
- `GITHUB_TOKEN` - For GitHub API (optional)
- `SMTP_USERNAME` - Email account
- `SMTP_PASSWORD` - Email app password
- `SMTP_FROM` - Sender email address
- `SMTP_TO` - Recipient email address(es)
- `REDDIT_CLIENT_ID` - Reddit API (optional)
- `REDDIT_CLIENT_SECRET` - Reddit API (optional)

## Best Practices

1. **Never commit `.env` files** - Always verify it's in `.gitignore`
2. **Use app passwords** - For Gmail, use app passwords (not your main password)
3. **Rotate credentials** - Regularly rotate API keys and tokens
4. **Limit token scopes** - Use minimum required permissions (e.g., `public_repo` only)
5. **Review before pushing** - Always check `git status` before committing

## Creating `.env.example`

Consider creating a `.env.example` file (safe to commit) with placeholder values:

```bash
# OpenRouter API Key
OPENROUTER_API_KEY=your_openrouter_api_key_here

# GitHub Personal Access Token (optional)
GITHUB_TOKEN=your_github_token_here

# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password_here
SMTP_FROM=your_email@gmail.com
SMTP_TO=your_email@gmail.com

# Reddit API (optional)
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
```

This helps others understand required environment variables without exposing your secrets.

