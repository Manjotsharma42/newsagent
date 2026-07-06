# Architecture & Implementation Guide

This document explains the architecture and design of the Multi-Language News AI Agent.

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    NEWS AI AGENT SYSTEM                      │
└─────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────┐
│  SCHEDULER (optional)                                         │
│  - Runs at intervals (default: 60 minutes)                   │
│  - Executes pipeline repeatedly                              │
└──────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────┐
│  FETCH PHASE                                                  │
│  NewsAPIClient                                               │
│  └─ Fetches top articles from NewsAPI                        │
│  └─ Returns: List of articles with title, description, URL   │
└──────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────┐
│  PROCESS PHASE                                                │
│  LLMProcessor                                                │
│  ├─ Summarization: GPT-3.5/4 → 2-3 sentence summary         │
│  └─ Translation: Translate to 8 languages                    │
│  └─ Returns: Enhanced articles with summaries & translations │
└──────────────────────────────────────────────────────────────┘
                              ↓
┌──────────────────────────────────────────────────────────────┐
│  DELIVER PHASE                                                │
│  DeliveryManager                                             │
│  ├─ Console Output (display formatted in terminal)           │
│  ├─ Database (save to SQLite)                               │
│  ├─ Email (send HTML digest)                                │
│  └─ Webhook (POST to API endpoint)                          │
└──────────────────────────────────────────────────────────────┘
```

## Component Breakdown

### 1. NewsAPIClient Class

**Purpose:** Fetch news articles from NewsAPI.org

**Methods:**
- `fetch_news(category, max_results)` → List of articles

**Flow:**
```python
NewsAPIClient(api_key)
    ↓
    fetch_news("technology", 5)
    ↓
    HTTP GET to https://newsapi.org/v2/top-headlines
    ↓
    Returns: [{title, description, url, source, publishedAt, ...}, ...]
```

**API Response Example:**
```json
{
  "status": "ok",
  "articles": [
    {
      "source": {"id": "bbc-news", "name": "BBC News"},
      "title": "Technology Breakthrough",
      "description": "Scientists announce...",
      "url": "https://...",
      "urlToImage": "https://...",
      "publishedAt": "2024-04-30T10:00:00Z"
    }
  ]
}
```

### 2. LLMProcessor Class

**Purpose:** Summarize and translate articles using OpenAI GPT

**Methods:**
- `summarize(title, content)` → 2-3 sentence summary in English
- `translate(text, target_language_code)` → Translated text

**Summarization Flow:**
```
Article Content (500 words)
    ↓
GPT Prompt: "Summarize in 2-3 sentences, focusing on key facts"
    ↓
OpenAI API Call (gpt-3.5-turbo)
    ↓
Response: "Key summary here..." (150 tokens)
```

**Translation Flow:**
```
English Summary
    ↓
For each language (es, fr, de, it, pt, ja, zh):
    ↓
    GPT Prompt: "Translate to [Language]"
    ↓
    OpenAI API Call
    ↓
    Translated Text
```

**Cost Optimization:**
- Summarize first (cheaper, once per article)
- Translate summary (not full article)
- Cache results in database

### 3. DeliveryManager Class

**Purpose:** Distribute processed articles to multiple channels

**Delivery Methods:**

#### Console Output
- Formatted display in terminal
- No configuration needed
- Best for testing/debugging

#### Database (SQLite)
- Store articles for later retrieval
- Schema:
  ```sql
  news_articles:
    - id (INT, primary key)
    - title (TEXT)
    - source (TEXT)
    - summary_en (TEXT)
    - url (TEXT)
    - published_at (TIMESTAMP)
    - processed_at (TIMESTAMP)
    - translations (JSON)
  ```

#### Email
- HTML formatted digest
- Multiple recipients
- Gmail integration (app-specific password)

#### Webhook
- POST request to custom endpoint
- JSON payload with articles
- For integration with external systems

### 4. Scheduler Class

**Purpose:** Schedule repeated execution

**Modes:**
1. **One-Time:** `python "news ai agent.py" --run-once`
   - Fetch, process, deliver
   - Exit

2. **Scheduled:** `python "news ai agent.py" --schedule`
   - Run on startup (if configured)
   - Run every N minutes (default: 60)
   - Keep running in background

**Implementation:**
```python
schedule.every(60).minutes.do(run_agent)
while True:
    schedule.run_pending()
    time.sleep(60)
```

## Data Flow

### Complete Pipeline

```
INPUT: Category (e.g., "technology")
│
├─→ NewsAPIClient.fetch_news("technology")
│   └─→ 5 articles with title, description, URL
│
├─→ For each article:
│   ├─→ LLMProcessor.summarize(title, description)
│   │   └─→ English summary (150 tokens)
│   │
│   └─→ LLMProcessor.translate(summary, each_language)
│       └─→ 8 translated summaries
│
├─→ Aggregate into processed_articles
│   ├─→ title_en, summary_en, source, url, publishedAt
│   └─→ translations: {es: {title, summary}, fr: {...}, ...}
│
└─→ DeliveryManager delivers via all enabled methods
    ├─→ save_to_console(articles)
    ├─→ save_to_database(articles)
    ├─→ send_email(articles)
    └─→ send_webhook(articles)
```

### Database Schema

```sql
CREATE TABLE news_articles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,           -- Original English title
    source TEXT,                   -- News source (BBC, Reuters, etc.)
    summary_en TEXT,               -- English summary
    url TEXT UNIQUE,               -- Article URL
    published_at TIMESTAMP,        -- Original publication date
    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,  -- When processed
    translations TEXT              -- JSON: {"es": {title, summary}, ...}
);
```

## Configuration System

### Hierarchy

```
1. Default values in code
   ↓
2. config.py (configuration module)
   ↓
3. .env file (environment variables)
   ↓
4. Command-line arguments (overrides)
```

### Key Settings

| Setting | Default | Impact |
|---------|---------|--------|
| `MAX_ARTICLES_PER_RUN` | 5 | Articles fetched per run |
| `SCHEDULE_INTERVAL_MINUTES` | 60 | Minutes between runs |
| `LLM_MODEL` | gpt-3.5-turbo | Quality vs Cost |
| `LLM_TEMPERATURE` | 0.7 | Creativity (0=deterministic, 1=creative) |

## Error Handling

### Graceful Degradation

```
Fetch News
├─ Fails? → Log error, return empty list
│
Process Articles
├─ Summarization fails? → Use first 200 chars of article
├─ Translation fails? → Skip that language, continue
│
Delivery
├─ Email fails? → Log error, continue to database
├─ Database fails? → Log error, continue to console
```

### Logging Levels

```
DEBUG  - Detailed operation info
INFO   - General messages (fetch started, article processed)
WARNING - Non-fatal issues (translation failed but continued)
ERROR  - Failures (API key invalid, database error)
```

## API Integration

### NewsAPI

```
Request:
GET https://newsapi.org/v2/top-headlines
  ?category=technology
  &pageSize=5
  &sortBy=publishedAt
  &language=en
  &apiKey=YOUR_KEY

Response (200 OK):
{
  "status": "ok",
  "totalResults": 38,
  "articles": [
    {
      "source": {...},
      "title": "...",
      "description": "...",
      "url": "...",
      ...
    }
  ]
}

Errors:
401 Unauthorized → Invalid API key
429 Too Many Requests → Rate limit exceeded
500 Server Error → API down
```

### OpenAI API

```
Request:
POST https://api.openai.com/v1/chat/completions
{
  "model": "gpt-3.5-turbo",
  "messages": [
    {"role": "system", "content": "You are a translator..."},
    {"role": "user", "content": "Translate this: ..."}
  ],
  "temperature": 0.7,
  "max_tokens": 300
}

Response (200 OK):
{
  "id": "chatcmpl-...",
  "object": "chat.completion",
  "choices": [
    {
      "message": {
        "role": "assistant",
        "content": "Translated text here..."
      }
    }
  ],
  "usage": {
    "prompt_tokens": 50,
    "completion_tokens": 45,
    "total_tokens": 95
  }
}

Cost: $0.0005 per 1K tokens
```

## Performance Considerations

### Optimization Strategies

1. **Reduce API Calls:**
   - Summarize once, translate many
   - Cache translations in database
   - Batch requests where possible

2. **Cost Reduction:**
   - Use gpt-3.5-turbo ($0.0005 per 1K tokens)
   - Instead of gpt-4 ($0.003 per 1K tokens)
   - Reduce MAX_ARTICLES_PER_RUN

3. **Speed Improvement:**
   - Parallel API calls (future enhancement)
   - Local LLM with Ollama (offline)
   - Caching/memoization

### Cost Estimate

Per run (5 articles, 8 languages):
- NewsAPI: Free (100 requests/day included)
- OpenAI:
  - 5 summarizations: ~500 tokens × $0.0005 = $0.00025
  - 35 translations (5 × 7 languages): ~3,500 tokens × $0.0005 = $0.00175
  - Total per run: ~$0.002
  - Monthly (3x/day): ~$0.18

## Security

### Secrets Management

```
Never commit to git:
├─ .env (contains API keys)
├─ news_agent.db (might contain sensitive info)
└─ Other credentials

Always commit:
├─ .env.example (template without keys)
├─ Source code files
└─ Configuration structure
```

### API Key Security

```
Risks:
├─ Exposed in logs
├─ Committed to version control
├─ Visible in command-line history
└─ Shared in error messages

Mitigation:
├─ Use environment variables (.env)
├─ Gitignore .env file
├─ Rotate keys regularly
└─ Log only key prefix/last 4 chars
```

## Extension Points

### Add Custom Delivery Method

```python
class DeliveryManager:
    @staticmethod
    def send_slack(articles):
        """Send to Slack channel"""
        # Implementation here
        pass

# Then call in MultiLanguageNewsAgent.run():
self.delivery_manager.send_slack(processed_articles)
```

### Add Custom Summarization

```python
def custom_summarize(title, content):
    # Use different model or technique
    # E.g., extractive summarization, template-based, etc.
    pass
```

### Add Custom Translation Provider

```python
# Use Google Translate API instead of OpenAI
from google.cloud import translate_v2

def translate_google(text, lang_code):
    result = client.translate_text(text, target_language=lang_code)
    return result['translatedText']
```

## Testing Strategy

### Unit Tests (Future)
```python
def test_summarize():
    processor = LLMProcessor(key)
    summary = processor.summarize("Title", "Long content...")
    assert len(summary) < 200
    assert "Title" not in summary or "title" relevant

def test_fetch_news():
    client = NewsAPIClient(key)
    articles = client.fetch_news("technology", 5)
    assert len(articles) <= 5
    assert all('title' in a for a in articles)
```

### Integration Tests (Future)
```python
def test_full_pipeline():
    agent = MultiLanguageNewsAgent()
    count, articles = agent.run()
    assert count > 0
    assert all('translations' in a for a in articles)
```

## Monitoring & Metrics (Future)

```python
metrics = {
    "articles_processed": 0,
    "api_calls": 0,
    "errors": 0,
    "avg_processing_time": 0,
    "database_size": 0,
}
```

---

**Last Updated:** 2026-04-30  
**Version:** 1.0.0  
**Status:** Production Ready ✅
