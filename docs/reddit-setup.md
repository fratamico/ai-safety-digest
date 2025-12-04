# Reddit API Setup

Reddit requires API approval for OAuth applications. This guide covers the setup process once your application is approved.

## Prerequisites

- Reddit API application approval (submit at https://www.reddit.com/prefs/apps)
- Python environment with `praw` installed: `pip install praw`

## Setup Process

### Step 1: Create Reddit OAuth Application

1. Navigate to https://www.reddit.com/prefs/apps
2. If presented with Devvit options, select the option to create a classic OAuth app (e.g., "Devvit doesn't work for my use case")
3. Alternatively, use the legacy interface: https://old.reddit.com/prefs/apps
4. Click "create app" or "create another app"
5. Complete the form:
   - **Name**: `AI Safety Digest` (or your preferred name)
   - **Type**: Select **"script"** (or "personal use script")
   - **Description**: Optional description
   - **Redirect URI**: `http://localhost:8080` (required for script apps, not actively used)
6. Click "create app"

### Step 2: Retrieve Credentials

After creating the app, you'll see:
- **Client ID**: String displayed under the app name (format: `abc123def456ghi`)
- **Client Secret**: Value in the "secret" field (format: `xyz789_secret_abc123`)

### Step 3: Configure Environment Variables

Add your credentials to the `.env` file:

```bash
REDDIT_CLIENT_ID=your_client_id_here
REDDIT_CLIENT_SECRET=your_client_secret_here
```

**Note**: The `.env` file is already in `.gitignore` and will not be committed to version control.

### Step 4: Enable Reddit in Configuration

Edit `config/sources.yaml` and uncomment the `reddit:` section:

```yaml
reddit:
  subreddits:
    - "LocalLLaMA"
    - "MLSafety"
    - "ControlProblem"
    - "MachineLearning"
    - "LanguageTechnology"
  sort: "hot"  # Options: hot, new, top, rising
  max_posts: 25  # Max posts per subreddit
  use_praw: true  # Required: set to true
```

### Step 5: Verify Setup

Test the Reddit integration:

```bash
python scripts/test_reddit.py
```

If successful, the pipeline will automatically include Reddit posts in the weekly digest.

## Technical Details

- **Authentication**: OAuth2 via `praw` library
- **Access Level**: Read-only (public posts only)
- **Rate Limits**: 60 requests per minute for OAuth applications
- **No User Account Required**: Script apps operate without user credentials

## Troubleshooting

**"Invalid credentials"**
- Verify Client ID and Client Secret are correct
- Ensure credentials are in `.env` file (not config.yaml)

**"403 Forbidden"**
- Confirm `use_praw: true` is set in `config/sources.yaml`
- Verify credentials are correctly formatted (no extra spaces)

**"Module not found: praw"**
- Install the library: `pip install praw`

**"Reddit API blocked"**
- Ensure your application has been approved by Reddit
- Check that you're using a "script" type application (not web app)

