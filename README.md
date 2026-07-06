# Multi-Language News AI Agent 📰

A powerful, production-ready news aggregation and processing agent that fetches news from NewsAPI, summarizes articles using OpenAI's GPT models, translates content to 8+ languages, and delivers via multiple channels.

## Features ✨

- **🌍 Multi-Language Support**: Automatically translates news to 8 languages (English, Spanish, French, German, Italian, Portuguese, Japanese, Chinese)
- **📡 NewsAPI Integration**: Fetches latest news across multiple categories
- **🤖 AI Summarization**: Uses OpenAI GPT to create concise, accurate summaries
- **🗣️ Auto-Translation**: Translates summaries to target languages
- **📧 Multiple Delivery Methods**:
  - Console output (for testing/development)
  - Email delivery (HTML formatted digests)
  - SQLite database storage
  - Webhook integration (REST API)
- **⏰ Scheduled Execution**: Runs on schedule or on-demand
- **📊 Comprehensive Logging**: Full audit trail of all operations
- **⚙️ Highly Configurable**: Environment-based configuration

## Supported Languages

| Code | Language |
|------|----------|
| en   | English  |
| es   | Spanish  |
| fr   | French   |
| de   | German   |
| it   | Italian  |
| pt   | Portuguese |
| ja   | Japanese |
| zh   | Chinese (Simplified) |

## Prerequisites

- Python 3.8+
- OpenAI API key
- NewsAPI key (get free tier at https://newsapi.org)
- Optional: Email credentials (for email delivery)

## Installation

1. **Clone and setup**:
```bash
cd "ai agent 1"
```

2. **Create virtual environment** (optional but recommended):
```bash
python -m venv venv
.\venv\Scripts\activate  # Windows
# or: source venv/bin/activate  # Mac/Linux
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Configure environment variables**:
```bash
# Copy the example file
copy .env.example .env

# Edit .env with your credentials:
# - NEWSAPI_KEY: Get from https://newsapi.org
# - OPENAI_API_KEY: Get from https://platform.openai.com
# - (Optional) Email credentials for email delivery
# - (Optional) Webhook URL for API delivery
```

## Quick Start

### Run Once (Fetch and Process News)
```bash
python "news ai agent.py" --run-once
```

### Run with Specific Category
```bash
python "news ai agent.py" --run-once --category technology
```

Available categories:
- `general` (default)
- `business`
- `entertainment`
- `health`
- `science`
- `sports`
- `technology`

### Run with Scheduler (Continuous)
```bash
python "news ai agent.py" --schedule
```

This will run according to `SCHEDULE_INTERVAL_MINUTES` in your `.env` file (default: 60 minutes).

## Configuration

Edit `.env` file to customize:

```env
# API Keys (Required)
NEWSAPI_KEY=your_key_here
OPENAI_API_KEY=your_key_here

# Delivery Methods (Optional)
# Enable/disable each delivery method
# Set to true to enable, false to disable

# Email Configuration (if enabled)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_SENDER=your_email@gmail.com
EMAIL_PASSWORD=your_app_password
EMAIL_RECIPIENTS=recipient@example.com,another@example.com

# Webhook Configuration (if enabled)
WEBHOOK_URL=https://your-webhook-endpoint.com

# Scheduling
SCHEDULE_INTERVAL_MINUTES=60  # Run every 60 minutes
RUN_ON_STARTUP=true           # Run immediately on startup

# Processing
MAX_ARTICLES_PER_RUN=5        # Number of articles per run
LLM_MODEL=gpt-3.5-turbo       # Can also use gpt-4

# Logging
LOG_LEVEL=INFO                # DEBUG, INFO, WARNING, ERROR
```

## Usage Examples

### Example 1: Fetch and Display Technology News Once
```bash
python "news ai agent.py" --run-once --category technology
```

### Example 2: Scheduled Execution
```bash
python "news ai agent.py" --schedule
```
The agent will:
1. Run immediately on startup (if `RUN_ON_STARTUP=true`)
2. Fetch top news articles
3. Summarize in English using GPT
4. Translate to 8 languages
5. Deliver to all enabled channels
6. Schedule next run in 60 minutes
7. Repeat

### Example 3: Email Delivery Setup

First, enable email delivery in `.env`:
```env
# Email Configuration
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
EMAIL_SENDER=your_email@gmail.com
EMAIL_PASSWORD=your_app_password  # Use app-specific password for Gmail
EMAIL_RECIPIENTS=boss@company.com,team@company.com
```

Then enable in code or set environment variable. The agent will email formatted news digests to all recipients.

### Example 4: Database Storage

The agent automatically saves to SQLite database with:
- Article title and source
- English summary
- All translations
- Processing timestamp
- Original article URL

Query the database:
```python
import sqlite3

conn = sqlite3.connect("news_agent.db")
cursor = conn.cursor()
cursor.execute("SELECT title, summary_en, processed_at FROM news_articles LIMIT 5")
for row in cursor.fetchall():
    print(row)
```

### Example 5: Custom Webhook Integration

Configure webhook in `.env`:
```env
WEBHOOK_URL=https://my-api.example.com/news
```

The agent sends a POST request with:
```json
{
  "timestamp": "2024-04-30T10:30:00",
  "articles": [
    {
      "title_en": "...",
      "summary_en": "...",
      "source": {"name": "BBC News"},
      "url": "...",
      "translations": {
        "es": {"summary": "...", "title": "..."},
        "fr": {"summary": "...", "title": "..."}
      }
    }
  ],
  "count": 1
}
```

## Project Structure

```
ai agent 1/
├── news ai agent.py       # Main agent application
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create from .env.example)
├── .env.example           # Example environment file
├── news_agent.db          # SQLite database (auto-created)
└── README.md              # This file
```

## API Usage

### NewsAPI
- **Endpoint**: https://newsapi.org/v2
- **Free Tier**: 100 requests/day
- **Rate Limit**: 1 request/second

### OpenAI API
- **Endpoint**: https://api.openai.com/v1
- **Models**: gpt-3.5-turbo (faster, cheaper) or gpt-4 (more accurate)
- **Pricing**: Pay-per-token (see https://platform.openai.com/pricing)

## Troubleshooting

### "API Key Error"
- Verify `NEWSAPI_KEY` is correct and active at https://newsapi.org/account
- Verify `OPENAI_API_KEY` is correct at https://platform.openai.com/account/api-keys

### "No articles found"
- Check internet connection
- Verify category exists
- Check NewsAPI rate limits

### "Email not sending"
- For Gmail: Use app-specific password (not account password)
- Enable "Less secure app access"
- Verify SMTP settings

### "Database locked"
- Close any other applications accessing `news_agent.db`
- Check file permissions

## Performance Tips

1. **Optimize costs**: Use `gpt-3.5-turbo` instead of `gpt-4`
2. **Batch processing**: Increase `SCHEDULE_INTERVAL_MINUTES` for less frequent runs
3. **Limit articles**: Reduce `MAX_ARTICLES_PER_RUN` to process fewer articles per run
4. **Skip languages**: Modify `SUPPORTED_LANGUAGES` in `config.py` to translate to fewer languages

## Advanced Customization

### Add Custom News Categories
Edit `config.py`:
```python
NEWS_CATEGORIES = ["general", "business", "custom"]
```

### Change Summarization Prompt
Edit `config.py`:
```python
SUMMARIZATION_PROMPT_TEMPLATE = """Your custom prompt..."""
```

### Add Database Filters
Modify `DeliveryManager.save_to_database()` in `news ai agent.py`

### Custom Delivery Method
Add new class to `DeliveryManager` and call it from `MultiLanguageNewsAgent.run()`

## Logging

The agent logs all operations. View logs:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

Log levels:
- `DEBUG`: Detailed operational info
- `INFO`: General operational messages
- `WARNING`: Warning messages
- `ERROR`: Error messages only

## Security Considerations

1. **Never commit `.env` file** - Only commit `.env.example`
2. **Use environment variables** for all secrets
3. **Rotate API keys** regularly
4. **Use app-specific passwords** for email
5. **Restrict webhook access** with authentication tokens
6. **Sanitize database inputs** if adding features

## Dependencies

- `requests`: HTTP client for APIs
- `openai`: OpenAI API client
- `schedule`: Job scheduling
- `python-dotenv`: Environment variable management
- `python-dateutil`: Date/time utilities

## License

MIT License - Feel free to use and modify

## Support

For issues or questions:
1. Check the troubleshooting section
2. Verify all API keys are correct
3. Check logs for detailed error messages
4. Review configuration in `.env`

## Future Enhancements

- [ ] Support for more news sources (BBC, Reuters, CNN)
- [ ] Custom summarization length
- [ ] Sentiment analysis
- [ ] Keyword extraction
- [ ] Advanced filtering options
- [ ] Web dashboard
- [ ] Discord/Slack integration
- [ ] Vector embeddings for similarity search
- [ ] Multi-source aggregation
- [ ] Advanced caching

## Contributing

Suggestions and improvements welcome! Consider:
- Adding support for more languages
- Implementing additional delivery methods
- Optimizing summarization quality
- Adding monitoring/metrics

---

**Created**: 2024 | **Last Updated**: 2026 | **Status**: Production Ready ✅
