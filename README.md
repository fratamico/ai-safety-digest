# AI Safety & Red Teaming Digest

Automated weekly digest of the latest developments in AI safety, red teaming, evaluations, alignment research, and real-world AI incidents. The system automatically discovers, curates, and summarizes content from multiple sources using a hybrid filtering approach (cheap heuristics + LLM judging).

## Features

- **Multi-source ingestion**: arXiv papers, RSS feeds, GitHub releases, news articles, Hacker News, Reddit
- **Smart filtering**: Hybrid approach using cheap heuristics + LLM relevance judging (via OpenRouter)
- **Weekly email digest**: Automatically sends curated digest to your email
- **Run history**: Tracks everything scraped and what made it into each digest
- **Cost-effective**: ~$0.05 per week for LLM judging

## Quick Start

### 1. Install Dependencies

```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment Variables

Create a `.env` file in the project root with the following:

```bash
# OpenRouter API Key (for LLM judging)
OPENROUTER_API_KEY=your_openrouter_api_key_here

# GitHub Personal Access Token (optional, for higher rate limits)
GITHUB_TOKEN=your_github_token_here

# Email Configuration (Gmail)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_gmail_address@gmail.com
SMTP_PASSWORD=your_gmail_app_password  # See Gmail setup below
SMTP_FROM=your_gmail_address@gmail.com
SMTP_TO=your_gmail_address@gmail.com

# Reddit API (optional, if approved)
REDDIT_CLIENT_ID=your_reddit_client_id
REDDIT_CLIENT_SECRET=your_reddit_client_secret
```

**Important**: Never commit your `.env` file to git. It's already in `.gitignore`.

### 3. Gmail Setup

To send emails via Gmail, you need to create an **App Password** (not your regular password):

1. Go to [Google Account Security](https://myaccount.google.com/security)
2. Enable **2-Step Verification** if not already enabled
3. Go to **App passwords** → Create new app password
4. Select "Mail" and your device
5. Copy the 16-character password and use it as `SMTP_PASSWORD` in `.env`

### 4. Configure Email in `config/config.yaml`

Set `email.enabled: true` in `config/config.yaml`:

```yaml
email:
  enabled: true
  smtp_host: "smtp.gmail.com"
  smtp_port: 587
  use_tls: true
  # ... rest uses values from .env
```

### 5. Run the Pipeline

```bash
python main.py
```

This will:
1. Fetch articles from all configured sources
2. Pre-filter using cheap heuristics (~1,700 → ~1,400 articles)
3. Judge remaining articles with LLM (~$0.05 cost)
4. Rank and select top 50 articles
5. Generate digest markdown file
6. Send email digest (if enabled)
7. Save run history to `data/history.db`

## What You Get

### Weekly Email Digest

A curated email containing:
- Top 50 most relevant articles
- Organized by source (arXiv, GitHub, News, etc.)
- Links to original articles
- Relevance scores and summaries

**Example Digest**: See [`examples/example-digest.md`](examples/example-digest.md) for a sample output.

### Output Files

- `output/digest.md` - Full markdown digest (generated weekly)
- `output/scripts/podcast_script_*.md` - Podcast script (for future audio generation)
- `data/history.db` - SQLite database with complete run history

## Configuration

### Sources (`config/sources.yaml`)

Configure which sources to ingest:
- **arXiv**: Search queries, date ranges, max results
- **RSS**: List of RSS feed URLs
- **GitHub**: Repositories to monitor for releases
- **News**: Google News search queries
- **Hacker News**: Feed types (front_page, best, new)
- **Reddit**: Subreddits (requires API approval)

### Filtering (`config/config.yaml`)

- **Pre-filter keywords**: Keywords for initial filtering
- **LLM Judge**: Model selection, batch size
- **Diversity constraints**: Max articles per repo/source
- **Final article count**: Default 50

## Weekly Automation

### Option 1: Cron Job (Linux/Mac)

Add to your crontab (`crontab -e`):

```bash
# Run every Monday at 9 AM
0 9 * * 1 cd /path/to/red_teaming_digest && /path/to/venv/bin/python main.py >> logs/pipeline.log 2>&1
```

### Option 2: GitHub Actions (Coming Soon)

Set up a GitHub Actions workflow to run weekly and send emails.

## Cost Breakdown

- **OpenRouter API**: ~$0.05 per week (Gemini Flash Lite, ~40-80 articles judged)
- **Email**: Free (Gmail)
- **Storage**: Minimal (SQLite database)

## Project Structure

```
red_teaming_digest/
├── config/
│   ├── config.yaml          # Main configuration
│   └── sources.yaml          # Source-specific settings
├── docs/                     # Documentation
│   ├── github-setup.md      # GitHub API setup guide
│   ├── reddit-setup.md      # Reddit API setup guide
│   ├── filtering-system.md  # Filtering system documentation
│   └── security.md           # Security checklist
├── scripts/                  # Utility scripts
│   ├── test_github.py        # GitHub setup verification
│   └── test_reddit.py        # Reddit setup verification
├── src/
│   ├── ingestion/           # Article fetchers (arXiv, RSS, GitHub, etc.)
│   ├── filtering/           # Pre-filter + LLM judge + ranker
│   ├── summarization/       # Email summaries + podcast scripts
│   ├── storage/             # Run history database
│   ├── notifications/       # Email sender
│   └── pipeline.py          # Main orchestrator
├── output/                  # Generated digests and scripts
├── data/                    # SQLite database (run history)
├── main.py                  # Entry point
└── requirements.txt         # Python dependencies
```

## Troubleshooting

### "Email sending disabled in config"
- Set `email.enabled: true` in `config/config.yaml`

### "LLM judge disabled (no API key)"
- Add `OPENROUTER_API_KEY` to `.env`
- Get key from [OpenRouter.ai](https://openrouter.ai)

### "GitHub rate limit exceeded"
- Add `GITHUB_TOKEN` to `.env`
- Create token at [GitHub Settings → Developer settings → Personal access tokens](https://github.com/settings/tokens)
- See `docs/github-setup.md` for detailed instructions
- Test your setup: `python scripts/test_github.py`

### "Reddit API blocked"
- Reddit requires API approval for new apps
- See `docs/reddit-setup.md` for detailed instructions
- Test your setup: `python scripts/test_reddit.py`
- System works fine without Reddit

## Privacy & Security

- `.env` file is in `.gitignore` - never commit secrets
- `data/history.db` contains article content - consider adding to `.gitignore` if pushing to public repo
- Email credentials stored only in local `.env` file
- OpenRouter API key only used for article judging (not stored)

## Future Enhancements

- [ ] Podcast generation (ElevenLabs TTS)
- [ ] RSS feed for podcast episodes
- [ ] Web dashboard for digest history
- [ ] Custom keyword filtering per user
- [ ] Multi-recipient email lists

## License

MIT

## Contributing

This is a personal project, but suggestions and improvements are welcome!

