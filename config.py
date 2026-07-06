"""
Configuration management for the multi-language news agent.
"""
import os
from dotenv import load_dotenv

load_dotenv()

# API Keys and URLs
NEWSAPI_KEY = os.getenv("NEWSAPI_KEY", "your_newsapi_key_here")
NEWSAPI_URL = "https://newsapi.org/v2"
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
GEMINI_API_KEY_2 = os.getenv("GEMINI_API_KEY_2", "")
GEMINI_API_KEY_3 = os.getenv("GEMINI_API_KEY_3", "")
GEMINI_API_KEYS = [k for k in [GEMINI_API_KEY, GEMINI_API_KEY_2, GEMINI_API_KEY_3] if k]

# GNews API
GNEWS_API_KEY = os.getenv("GNEWS_API_KEY", "")
GNEWS_URL = "https://gnews.io/api/v4"

# NewsData.io API
NEWSDATA_API_KEY = os.getenv("NEWSDATA_API_KEY", "")
NEWSDATA_URL = "https://newsdata.io/api/1"

# The Guardian API
GUARDIAN_API_KEY = os.getenv("GUARDIAN_API_KEY", "")
GUARDIAN_URL = "https://content.guardianapis.com"

# NewsCatcher API
NEWSCATCHER_API_KEY = os.getenv("NEWSCATCHER_API_KEY", "")
NEWSCATCHER_URL = "https://api.newscatcherapi.com/v2"

# Mediastack API
MEDIASTACK_API_KEY = os.getenv("MEDIASTACK_API_KEY", "")
MEDIASTACK_URL = "http://api.mediastack.com/v1"

# Currents API
CURRENTS_API_KEY = os.getenv("CURRENTS_API_KEY", "")
CURRENTS_URL = "https://api.currentsapi.services/v1"

# Default news provider
DEFAULT_NEWS_PROVIDER = os.getenv("DEFAULT_NEWS_PROVIDER", "newsapi")
NEWS_PROVIDERS = {
    "newsapi": "NewsAPI.org",
    "gnews": "GNews",
    "newsdata": "NewsData.io",
    "guardian": "The Guardian",
    "newscatcher": "NewsCatcher",
    "mediastack": "Mediastack",
    "currents": "Currents API",
}

# Language Configuration
SUPPORTED_LANGUAGES = {
    "en": "English",
    "es": "Spanish",
    "fr": "French",
    "de": "German",
    "it": "Italian",
    "pt": "Portuguese",
    "ja": "Japanese",
    "zh": "Chinese (Simplified)",
    "hi": "Hindi",
}

# LLM Configuration (Gemini)
LLM_MODEL = "gemini-2.0-flash"
LLM_TEMPERATURE = 0.7
SUMMARIZATION_PROMPT_TEMPLATE = """
Summarize the following news article in 2-3 sentences, focusing on the key facts and impact:

Article Title: {title}
Article Content: {content}

Summary:
"""

# News Fetching Configuration
DEFAULT_NEWS_CATEGORY = "general"
DEFAULT_SORT_BY = "publishedAt"
MAX_ARTICLES_PER_RUN = 5
NEWS_CATEGORIES = ["general", "business", "entertainment", "health", "science", "sports", "technology"]

# Delivery Configuration
DELIVERY_METHODS = {
    "console": True,
    "email": True,
    "database": True,
    "api_webhook": False,
    "whatsapp": False,
}

# Supported output formats
SUPPORTED_FORMATS = ["json", "markdown", "plain_text", "csv"]
DEFAULT_OUTPUT_FORMAT = "plain_text"

# Dynamic delivery configuration (set at runtime)
DELIVERY_FILE_PATH = None
DELIVERY_FORMAT = DEFAULT_OUTPUT_FORMAT
DELIVERY_EMAIL_RECIPIENT = None

# Email Configuration (if enabled)
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
EMAIL_SENDER = os.getenv("EMAIL_SENDER", "manjotsharma42@gmail.com")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "your_app_password")
EMAIL_RECIPIENTS = os.getenv("EMAIL_RECIPIENTS", "rakshas582@gmail.com").split(",")

# Database Configuration (if enabled)
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///news_agent.db")

# Webhook Configuration (if enabled)
WEBHOOK_URL = os.getenv("WEBHOOK_URL", "https://your-webhook-endpoint.com")

# Scheduling Configuration
SCHEDULE_INTERVAL_MINUTES = int(os.getenv("SCHEDULE_INTERVAL_MINUTES", "60"))
SCHEDULE_TIME = os.getenv("SCHEDULE_TIME", "21:00")
RUN_ON_STARTUP = os.getenv("RUN_ON_STARTUP", "true").lower() == "true"

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
