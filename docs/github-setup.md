# GitHub API Setup

GitHub enforces rate limits for unauthenticated API requests (60 requests/hour). Using a Personal Access Token increases this limit to 5,000 requests/hour.

## Quick Setup

### Step 1: Create Personal Access Token

1. Navigate to: https://github.com/settings/tokens
2. Click **"Generate new token"** → **"Generate new token (classic)"**
3. Configure the token:
   - **Note**: `AI Safety Digest` (descriptive name)
   - **Expiration**: Select your preference (90 days, 1 year, or no expiration)
   - **Scopes**: Check **"public_repo"** (read-only access to public repositories)
4. Click **"Generate token"**
5. **Important**: Copy the token immediately (format: `ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`)

### Step 2: Configure Environment Variable

Add the token to your `.env` file:

```bash
GITHUB_TOKEN=ghp_your_token_here
```

### Step 3: Verify Configuration

The GitHub source is enabled by default in `config/sources.yaml`. Test the integration:

```bash
python scripts/test_github.py
```

## Security Considerations

- ✅ `.env` file is in `.gitignore` (not committed to version control)
- ✅ Token requires only `public_repo` scope (read-only access)
- ✅ Token can be revoked at any time from GitHub settings
- ⚠️ Never commit tokens to version control

## Troubleshooting

**"Invalid token"**
- Verify the full token was copied (starts with `ghp_`)
- Check for extra spaces or line breaks

**"Rate limit exceeded"**
- Confirm token is being loaded from `.env` file
- Verify token has `public_repo` scope enabled

**"403 Forbidden"**
- Ensure `public_repo` scope is checked in token settings
- Verify token hasn't expired

