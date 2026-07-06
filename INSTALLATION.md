# Getting Started with the Multi-Language News AI Agent

This guide walks you through setting up and running the news agent on your system.

## Prerequisites

- **Python 3.8+** - Download from https://www.python.org/downloads/
- **API Keys:**
  - NewsAPI Key (free: https://newsapi.org)
  - OpenAI API Key (free trial available: https://platform.openai.com)

## Installation Steps

### Step 1: Verify Python Installation

```bash
python --version
```

Expected output: `Python 3.8.0` or higher

### Step 2: Set Up Virtual Environment (Recommended)

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` at the beginning of your terminal line.

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `requests` - HTTP client
- `openai` - OpenAI API client  
- `schedule` - Job scheduling
- `python-dotenv` - Environment variable management

### Step 4: Get Your API Keys

#### Get NewsAPI Key:
1. Visit https://newsapi.org
2. Click "Sign Up" or "Sign In"
3. Complete registration
4. Navigate to your account page
5. Copy your API key

#### Get OpenAI API Key:
1. Visit https://platform.openai.com
2. Sign up or sign in with your account
3. Go to "API keys" section
4. Click "Create new secret key"
5. Copy the key (save it securely - you won't see it again)

### Step 5: Create and Configure .env File

**Option A: Automatic (Recommended)**
```bash
python quickstart.py
```
This will create `.env` from `.env.example` and guide you through setup.

**Option B: Manual**
1. Copy `.env.example` to `.env`
2. Open `.env` in your text editor
3. Add your API keys:
```env
NEWSAPI_KEY=your_key_here
OPENAI_API_KEY=your_key_here
```
4. Save the file

### Step 6: Verify Setup

```bash
python quickstart.py
```

This script will:
- ✅ Check if dependencies are installed
- ✅ Validate API keys are configured
- ✅ Verify delivery methods
- ✅ Print quick start guide

## Running Your First News Agent

### Test Run (One-Time Execution)

```bash
python "news ai agent.py" --run-once
```

**Expected Output:**
```
📰 MULTI-LANGUAGE NEWS AGENT - 2024-04-30 10:30:00
================================================================================

Article 1:
  Source: BBC News
  Title (EN): Breaking News Story
  Summary (EN): A concise summary of the article...
  Published: 2024-04-30T10:00:00Z
  URL: https://...

  Translations:
    Spanish:
      Un resumen conciso del artículo...
    French:
      Un résumé concis de l'article...
    [... more languages ...]

================================================================================
```

### Run with Specific Category

Available categories: `general`, `business`, `entertainment`, `health`, `science`, `sports`, `technology`

```bash
python "news ai agent.py" --run-once --category technology
```

### Run on Schedule (Continuous)

```bash
python "news ai agent.py" --schedule
```

The agent will:
1. Run immediately (if `RUN_ON_STARTUP=true`)
2. Process articles every 60 minutes (or your configured interval)
3. Continue running until you stop it (Ctrl+C)

## Configuration

Edit `.env` to customize:

```env
# News Source Settings
NEWSAPI_KEY=your_key_here
OPENAI_API_KEY=your_key_here

# Processing
MAX_ARTICLES_PER_RUN=5         # Articles per run
LLM_MODEL=gpt-3.5-turbo        # or gpt-4 for better quality

# Scheduling
SCHEDULE_INTERVAL_MINUTES=60   # Run every 60 minutes
RUN_ON_STARTUP=true            # Run immediately on start

# Logging
LOG_LEVEL=INFO                 # DEBUG, INFO, WARNING, ERROR

# Delivery Methods (enable/disable in code if needed)
# Console delivery is enabled by default
```

## Enable Additional Delivery Methods

### Email Delivery

1. **For Gmail:**
   - Go to https://myaccount.google.com/security
   - Enable 2-Step Verification
   - Generate an "App password" for Gmail
   - Add to `.env`:
   ```env
   EMAIL_SENDER=your_email@gmail.com
   EMAIL_PASSWORD=your_app_password
   EMAIL_RECIPIENTS=recipient@example.com,another@example.com
   ```

2. **For other email providers:**
   - Update `SMTP_SERVER` and `SMTP_PORT` in `.env`
   - Add your email credentials

3. **Enable in code:**
   - Edit `config.py`
   - Find `DELIVERY_METHODS` dictionary
   - Set `"email": True`

### Database Storage

The agent automatically saves to SQLite database. View stored articles:

```bash
python cli.py --query
python cli.py --stats
python cli.py --export --format json
```

### Webhook/API Integration

1. Set your webhook URL in `.env`:
```env
WEBHOOK_URL=https://your-api.example.com/news-webhook
```

2. Enable in `config.py`:
```python
DELIVERY_METHODS = {
    "api_webhook": True,  # Enable webhook
}
```

The agent will POST articles to your webhook endpoint.

## Common Commands

```bash
# One-time run
python "news ai agent.py" --run-once

# By category
python "news ai agent.py" --run-once --category business

# Continuous scheduler
python "news ai agent.py" --schedule

# Query database
python cli.py --query --limit 20

# Search database
python cli.py --query --search "keyword"

# Database stats
python cli.py --stats

# Export articles
python cli.py --export --format json

# Check configuration
python cli.py --check-config
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'openai'"

**Solution:** Install dependencies
```bash
pip install -r requirements.txt
```

### "Invalid API key" error

**Solution:** Verify your API keys
1. Check `.env` file exists and is in the project root
2. Verify key format is correct (no extra spaces/quotes)
3. Test keys at:
   - NewsAPI: https://newsapi.org/account
   - OpenAI: https://platform.openai.com/account/api-keys

### "No articles found"

**Possible causes:**
1. Internet connection issue
2. NewsAPI rate limit reached (100 requests/day free tier)
3. Invalid category name
4. News source may be down

**Solution:**
- Check internet connection
- Verify category name
- Try a different category
- Wait and retry (rate limit resets daily)

### "Email not sending"

**For Gmail:**
- Verify you've set up app-specific password (not regular password)
- Check "Less secure app access" is enabled
- Verify recipient addresses are correct

**For other providers:**
- Verify SMTP server and port
- Check credentials are correct
- Test credentials with SMTP client

### Database "locked" error

**Cause:** Multiple instances accessing database simultaneously

**Solution:**
- Close other instances of the agent
- Delete `news_agent.db` if corrupted
- Restart the agent

## Next Steps

1. **Read the full documentation:** Open [README.md](README.md)
2. **Explore advanced features:** Check [cli.py](cli.py) for database management
3. **Customize processing:** Edit [config.py](config.py) for your needs
4. **Add custom functionality:** Extend [utils.py](utils.py)

## File Structure Explained

```
ai agent 1/
├── news ai agent.py      ← Main agent application (start here)
├── config.py             ← Configuration settings
├── utils.py              ← Helper functions
├── cli.py                ← Database management CLI
├── quickstart.py         ← Setup wizard
├── requirements.txt      ← Python dependencies
├── .env                  ← Your API keys (create this)
├── .env.example          ← Template for .env
├── README.md             ← Full documentation
├── INSTALLATION.md       ← This file
├── package.json          ← Project metadata
└── news_agent.db         ← Auto-created database
```

## Tips for Success

✅ **Start simple:**
- Test with `--run-once` first
- Use console output (no setup needed)
- Add features incrementally

✅ **Save money:**
- Use `gpt-3.5-turbo` instead of `gpt-4`
- Start with fewer articles per run
- Run on a schedule instead of continuously

✅ **Monitor performance:**
- Enable `DEBUG` logging to see what's happening
- Check database growth with `cli.py --stats`
- Review API usage on provider dashboards

✅ **Secure your setup:**
- Never commit `.env` file to version control
- Use environment variables for secrets
- Rotate API keys periodically
- Use app-specific passwords for email

## Getting Help

If you encounter issues:

1. **Check the logs:**
   ```bash
   # Set logging level to DEBUG in .env
   LOG_LEVEL=DEBUG
   ```

2. **Verify configuration:**
   ```bash
   python cli.py --check-config
   ```

3. **Check documentation:**
   - [README.md](README.md) - Full feature documentation
   - API documentation:
     - https://newsapi.org/docs
     - https://platform.openai.com/docs

4. **Common error messages:**
   - See README.md Troubleshooting section

## Ready to Go! 🚀

You're all set! Run your first agent:

```bash
python "news ai agent.py" --run-once
```

Enjoy your multi-language news agent!
