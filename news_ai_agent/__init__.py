"""
Multi-language News AI Agent - Core library
"""

import sys
import logging
import json
import smtplib
import sqlite3
import requests
import schedule
import time
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Dict, List, Optional, Tuple

if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

from config import (
    NEWSAPI_KEY, GEMINI_API_KEY, GEMINI_API_KEYS,
    SUPPORTED_LANGUAGES, LLM_MODEL, LLM_TEMPERATURE,
    SUMMARIZATION_PROMPT_TEMPLATE, DEFAULT_NEWS_CATEGORY,
    MAX_ARTICLES_PER_RUN, DELIVERY_METHODS, SMTP_SERVER,
    SMTP_PORT, EMAIL_SENDER, EMAIL_PASSWORD, EMAIL_RECIPIENTS,
    DATABASE_URL, WEBHOOK_URL, LOG_LEVEL, RUN_ON_STARTUP,
    SCHEDULE_INTERVAL_MINUTES, SCHEDULE_TIME,
    SUPPORTED_FORMATS, DEFAULT_OUTPUT_FORMAT,
    DELIVERY_FILE_PATH, DELIVERY_FORMAT, DELIVERY_EMAIL_RECIPIENT,
    NEWS_PROVIDERS, DEFAULT_NEWS_PROVIDER
)

from core.news_fetcher import NewsAPIClient

logger = logging.getLogger(__name__)


class LLMProcessor:
    """Handles LLM-based text processing (summarization and translation)
    with automatic key rotation on quota exhaustion."""

    GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models"

    def __init__(self, api_keys: list):
        self.api_keys = api_keys
        self.current_idx = 0

    def _call_gemini(self, prompt: str, temperature: float, max_tokens: int) -> str:
        """Call Gemini via direct HTTP with instant key rotation on 429."""
        for attempt in range(len(self.api_keys)):
            key = self.api_keys[self.current_idx]
            url = f"{self.GEMINI_API_URL}/{LLM_MODEL}:generateContent?key={key}"
            payload = {
                "contents": [{"parts": [{"text": prompt}]}],
                "generationConfig": {
                    "temperature": temperature,
                    "maxOutputTokens": max_tokens,
                }
            }
            resp = requests.post(url, json=payload, timeout=15)
            if resp.status_code == 429:
                if self.current_idx < len(self.api_keys) - 1:
                    self.current_idx += 1
                    logger.warning(f"Key {self.current_idx}/{len(self.api_keys)} hit quota, rotating")
                    continue
                else:
                    logger.warning("All API keys exhausted")
                    resp.raise_for_status()
            resp.raise_for_status()
            return resp.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
        raise Exception("All API keys exhausted")

    def summarize(self, title: str, content: str) -> str:
        try:
            prompt = SUMMARIZATION_PROMPT_TEMPLATE.format(title=title, content=content)
            return self._call_gemini(prompt, LLM_TEMPERATURE, 150)
        except Exception as e:
            logger.error(f"Error summarizing article: {e}")
            return content[:200] + "..."

    def translate(self, text: str, target_language_code: str) -> str:
        if target_language_code == "en":
            return text
        target_language = SUPPORTED_LANGUAGES.get(target_language_code, "English")
        try:
            prompt = f"You are a professional translator. Translate to {target_language} only, no explanations.\n\n{text}"
            return self._call_gemini(prompt, 0.3, 300)
        except Exception as e:
            logger.error(f"Error translating to {target_language}: {e}")
            return text


class DeliveryManager:
    """Handles delivery of processed news through various methods"""

    @staticmethod
    def save_to_console(articles: List[Dict], output_format: str = "plain_text") -> None:
        if not DELIVERY_METHODS["console"]:
            return

        print("\n" + "="*80)
        print(f" NEWS MULTI-LANGUAGE NEWS AGENT - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f" Format: {output_format}")
        print("="*80 + "\n")

        if output_format == "json":
            import json
            print(json.dumps(articles, indent=2, ensure_ascii=False))
            return

        for i, article in enumerate(articles, 1):
            print(f"Article {i}:")
            print(f"  Source: {article.get('source', {}).get('name', 'Unknown')}")
            print(f"  Title (EN): {article.get('title_en', '')}")
            print(f"  Summary (EN): {article.get('summary_en', '')}")
            print(f"  Published: {article.get('publishedAt', 'Unknown')}")
            print(f"  URL: {article.get('url', '')}")

            if article.get('translations'):
                print(f"\n  Translations:")
                for lang_code, translation_data in article['translations'].items():
                    lang_name = SUPPORTED_LANGUAGES.get(lang_code, lang_code)
                    print(f"    {lang_name}:")
                    print(f"      {translation_data.get('summary', '')}")

            print("\n" + "-"*80 + "\n")

    @staticmethod
    def save_to_file(articles: List[Dict], output_format: str = "plain_text",
                     file_path: str = None) -> str:
        from utils import (
            export_articles_to_json,
            export_articles_to_markdown,
            export_articles_to_plain_text,
            export_articles_to_csv
        )

        export_functions = {
            "json": export_articles_to_json,
            "markdown": export_articles_to_markdown,
            "plain_text": export_articles_to_plain_text,
            "csv": export_articles_to_csv
        }

        export_func = export_functions.get(output_format, export_articles_to_plain_text)
        filename = export_func(articles, file_path)

        logger.info(f"Exported {len(articles)} articles to {filename}")
        return filename

    @staticmethod
    def save_to_database(articles: List[Dict]) -> None:
        if not DELIVERY_METHODS["database"]:
            return

        try:
            conn = sqlite3.connect("news_agent.db")
            cursor = conn.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS news_articles (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    source TEXT,
                    summary_en TEXT,
                    url TEXT UNIQUE,
                    published_at TIMESTAMP,
                    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    translations TEXT
                )
            """)

            for article in articles:
                cursor.execute("""
                    INSERT OR IGNORE INTO news_articles
                    (title, source, summary_en, url, published_at, translations)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    article.get('title_en', ''),
                    article.get('source', {}).get('name', ''),
                    article.get('summary_en', ''),
                    article.get('url', ''),
                    article.get('publishedAt', ''),
                    json.dumps(article.get('translations', {}))
                ))

            conn.commit()
            conn.close()
            logger.info(f"Saved {len(articles)} articles to database")
        except Exception as e:
            logger.error(f"Error saving to database: {e}")

    @staticmethod
    def send_email(articles: List[Dict]) -> None:
        if not DELIVERY_METHODS["email"]:
            return

        try:
            html_content = "<html><body>"
            html_content += f"<h1> News Digest - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</h1>"
            html_content += '<p style="color:#666;"> hindi </p>'
            html_content += "<hr>"

            for article in articles:
                title_en = article.get('title_en', '')
                summary_en = article.get('summary_en', '')
                content_full = article.get('content_full', summary_en)
                translations = article.get('translations', {})
                hindi = translations.get('hi', {})
                hindi_title = hindi.get('title', '')
                hindi_summary = hindi.get('summary', '')

                html_content += f"""
                <div style="margin-bottom: 25px; padding: 15px; border: 1px solid #ddd; border-radius: 8px;">
                    <h2 style="color:#1a73e8;">{title_en}</h2>
                    <p><strong>Source:</strong> {article.get('source', {}).get('name', 'Unknown')}</p>
                    <p><strong>Summary:</strong> {summary_en}</p>"""

                if hindi_title or hindi_summary:
                    html_content += f"""
                    <div style="background:#f0f8ff; padding:10px; margin-top:10px; border-radius:5px;">
                        <p style="font-size:1.1em; font-weight:bold;"> Hindi:</p>
                        <p><strong>{hindi_title or title_en}</strong></p>
                        <p>{hindi_summary or summary_en}</p>
                    </div>"""

                html_content += f"""
                    <p style="margin-top:10px;"><a href="{article.get('url', '')}" style="background:#1a73e8; color:white; padding:8px 16px; text-decoration:none; border-radius:4px;">Read full article </a></p>
                </div>"""

            html_content += "</body></html>"

            msg = MIMEMultipart("alternative")
            msg["Subject"] = f" News Digest - {datetime.now().strftime('%Y-%m-%d')}"
            msg["From"] = EMAIL_SENDER
            msg["To"] = ", ".join(EMAIL_RECIPIENTS)

            msg.attach(MIMEText(html_content, "html"))

            with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
                server.starttls()
                server.login(EMAIL_SENDER, EMAIL_PASSWORD)
                server.sendmail(EMAIL_SENDER, EMAIL_RECIPIENTS, msg.as_string())

            logger.info(f"Email sent to {len(EMAIL_RECIPIENTS)} recipients")
        except Exception as e:
            logger.error(f"Error sending email: {e}")

    @staticmethod
    def send_webhook(articles: List[Dict]) -> None:
        if not DELIVERY_METHODS["api_webhook"]:
            return

        try:
            payload = {
                "timestamp": datetime.now().isoformat(),
                "articles": articles,
                "count": len(articles)
            }

            response = requests.post(WEBHOOK_URL, json=payload, timeout=10)
            response.raise_for_status()
            logger.info(f"Webhook sent successfully. Status: {response.status_code}")
        except Exception as e:
            logger.error(f"Error sending webhook: {e}")


class MultiLanguageNewsAgent:
    """Main news agent orchestrating all components"""

    def __init__(self, provider: str = DEFAULT_NEWS_PROVIDER):
        self.news_client = NewsAPIClient(provider)
        self.llm_processor = LLMProcessor(GEMINI_API_KEYS)
        self.delivery_manager = DeliveryManager()

    def process_articles(self, articles: List[Dict]) -> List[Dict]:
        processed_articles = []

        for article in articles:
            try:
                title = article.get("title", "")
                content = article.get("description") or article.get("content") or ""

                if not content:
                    content = article.get("title", "")

                summary_en = self.llm_processor.summarize(title, content)

                translations = {"en": {"summary": summary_en, "title": title}}

                for lang_code, lang_name in SUPPORTED_LANGUAGES.items():
                    if lang_code != "en":
                        translated_summary = self.llm_processor.translate(summary_en, lang_code)
                        translated_title = self.llm_processor.translate(title, lang_code)
                        translations[lang_code] = {
                            "summary": translated_summary,
                            "title": translated_title
                        }

                processed_article = {
                    "title_en": title,
                    "summary_en": summary_en,
                    "content_full": content[:500] if content else summary_en,
                    "source": article.get("source", {}),
                    "url": article.get("url", ""),
                    "publishedAt": article.get("publishedAt", ""),
                    "image": article.get("urlToImage", ""),
                    "translations": translations
                }

                processed_articles.append(processed_article)
                logger.info(f"Processed article: {title}")

            except Exception as e:
                logger.error(f"Error processing article: {e}")
                continue

        return processed_articles

    def run(self, category: str = DEFAULT_NEWS_CATEGORY,
            output_format: str = DEFAULT_OUTPUT_FORMAT,
            delivery_dest: str = "console",
            file_path: str = None,
            provider: str = None,
            query: str = None) -> Tuple[int, List[Dict]]:
        if provider:
            self.news_client = NewsAPIClient(provider)

        provider_name = NEWS_PROVIDERS.get(self.news_client.provider, self.news_client.provider)
        logger.info(f" Starting news agent - Provider: {provider_name}, Category: {category}")
        logger.info(f" Output format: {output_format}")
        logger.info(f" Delivery: {delivery_dest}")
        if query:
            logger.info(f" Query: {query}")

        articles = self.news_client.fetch_news(category=category, query=query)

        if not articles:
            logger.warning("No articles fetched")
            return 0, []

        processed_articles = self.process_articles(articles)

        if not processed_articles:
            logger.warning("No articles processed")
            return 0, []

        if delivery_dest == "console":
            self.delivery_manager.save_to_console(processed_articles, output_format)
        elif delivery_dest == "file":
            filename = self.delivery_manager.save_to_file(processed_articles, output_format, file_path)
            print(f"\n News exported to: {filename}")
        elif delivery_dest == "email":
            self.delivery_manager.send_email(processed_articles)
        elif delivery_dest == "database":
            self.delivery_manager.save_to_database(processed_articles)
            print(f"\n News saved to database")
        elif delivery_dest == "webhook":
            self.delivery_manager.send_webhook(processed_articles)

        logger.info(f" Pipeline complete. Processed {len(processed_articles)} articles")
        return len(processed_articles), processed_articles


class Scheduler:
    """Handles scheduled execution of the news agent"""

    def __init__(self, agent: MultiLanguageNewsAgent,
                 delivery_dest: str = "console",
                 output_format: str = DEFAULT_OUTPUT_FORMAT,
                 file_path: str = None,
                 provider: str = None,
                 query: str = None):
        self.agent = agent
        self.delivery_dest = delivery_dest
        self.output_format = output_format
        self.file_path = file_path
        self.provider = provider
        self.query = query
        self.running = False

    def schedule_agent(self, interval_minutes: int = SCHEDULE_INTERVAL_MINUTES) -> None:
        schedule.every(interval_minutes).minutes.do(self.run_agent)
        logger.info(f"Agent scheduled to run every {interval_minutes} minutes")

    def schedule_daily_at(self, time_str: str = SCHEDULE_TIME) -> None:
        schedule.every().day.at(time_str).do(self.run_agent)
        logger.info(f"Agent scheduled to run daily at {time_str}")

    def run_agent(self) -> None:
        try:
            count, _ = self.agent.run(
                output_format=self.output_format,
                delivery_dest=self.delivery_dest,
                file_path=self.file_path,
                provider=self.provider,
                query=self.query
            )
            logger.info(f"Scheduled run complete: {count} articles processed")
        except Exception as e:
            logger.error(f"Error in scheduled run: {e}")

    def start(self) -> None:
        self.running = True
        logger.info(" Scheduler started")

        try:
            while self.running:
                schedule.run_pending()
                time.sleep(60)
        except KeyboardInterrupt:
            logger.info("Scheduler stopped")
            self.running = False

    def stop(self) -> None:
        self.running = False
        logger.info("Scheduler stopping...")
