# PythonAnywhere Deployment Guide

## Prerequisites
- [PythonAnywhere account](https://www.pythonanywhere.com) (Hacker plan $5/mo for 5-hour cron, or free for 1x/day)

---

## Step 1: Upload Project

### Option A: Git (easiest)
```bash
# Open a Bash console on PythonAnywhere
git clone <your-repo-url>
cd ai-agent-1
```

### Option B: Manual upload
1. On PA dashboard → **Files** tab
2. Upload all files from this project
3. Preserve folder structure

---

## Step 2: Create Virtual Environment & Install

```bash
mkvirtualenv news-agent --python=3.13
pip install -r requirements.txt
```

---

## Step 3: Configure .env

On PA's **Files** tab, create/edit `.env` with your keys:

```
NEWSAPI_KEY=your_key_here
GNEWS_API_KEY=your_key_here
GUARDIAN_API_KEY=your_key_here
GEMINI_API_KEY=your_key_here
GEMINI_API_KEY_2=your_key_here
GEMINI_API_KEY_3=your_key_here
EMAIL_SENDER=manjotsharma42@gmail.com
EMAIL_PASSWORD=your_app_password
EMAIL_RECIPIENTS=rakshas582@gmail.com
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
```

> **App Password:** Use the same Gmail app password from your `manjotsharma42@gmail.com` account.

---

## Step 4: Set Up Scheduled Task (Every 5 Hours)

### Option A: PythonAnywhere Paid (Hacker $5/mo)

1. Go to **Tasks** tab
2. Create **5 scheduled tasks**, one for each time:
   ```
   00:00  →  python /home/yourname/ai-agent-1/run_news.py
   05:00  →  python /home/yourname/ai-agent-1/run_news.py
   10:00  →  python /home/yourname/ai-agent-1/run_news.py
   15:00  →  python /home/yourname/ai-agent-1/run_news.py
   20:00  →  python /home/yourname/ai-agent-1/run_news.py
   ```
3. Make sure the virtualenv is activated — use the full Python path:
   ```
   /home/yourname/.virtualenvs/news-agent/bin/python /home/yourname/ai-agent-1/run_news.py
   ```

### Option B: Free (1x/day) + cron-job.org

1. Create a simple trigger script:
   ```python
   # trigger.py — minimal Flask app
   from flask import Flask
   import os, sys
   app = Flask(__name__)
   
   sys.path.insert(0, os.path.dirname(__file__))
   from config import LOG_LEVEL
   import logging
   logging.basicConfig(level=LOG_LEVEL)
   from news_ai_agent import MultiLanguageNewsAgent
   
   @app.route('/trigger')
   def trigger():
       agent = MultiLanguageNewsAgent(provider="newsapi")
       count, _ = agent.run(category="general", delivery_dest="email")
       return f"OK - {count} articles"
   ```

2. On PA, create a **Web app** → Manual config → Python 3.13 → WSGI file pointing to `trigger.py`

3. On [cron-job.org](https://cron-job.org) (free), create a job hitting:
   ```
   https://yourname.pythonanywhere.com/trigger
   ```
   Set interval: Every 5 hours

4. Secure it by adding a `?token=SECRET` query param

---

## Step 5: Test It

```bash
cd ~/ai-agent-1
python run_news.py
```

Check `manjotsharma42@gmail.com` sent mail or PA's error log.

---

## Step 6: Monitor

- **PA Console → Tasks tab** — view last run time and output
- **PA Files → `daily_news_log.txt`** — script output log
- Check Spam folder for first email delivery

---

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `ModuleNotFoundError: no module named '...'` | Run `workon news-agent` before `pip install` |
| Email not sent | Verify `EMAIL_PASSWORD` is correct Gmail app password |
| SMTP timeout | PA allows SMTP on port 587 — check `.env` values |
| Gemini 429 errors | All 3 keys hit free quota. Wait for reset or upgrade keys |
| `FileNotFoundError` for `.env` | Create `.env` manually on PA's Files tab |

---

## Cost Summary

| Service | Cost | What you get |
|---------|------|-------------|
| PythonAnywhere Hacker | $5/mo | 5 cron jobs → every 5 hours |
| OR PythonAnywhere Free + cron-job.org | $0/mo | 1x/day direct + unlimited via web trigger |
| NewsAPI | Free | 100 requests/day |
| Gemini API | Free | 1500 requests/day total across 3 keys |
| Gmail SMTP | Free | 500 emails/day |
