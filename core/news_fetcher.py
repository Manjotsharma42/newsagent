import logging
import requests
from typing import Dict, List, Optional
from datetime import datetime

from config import (
    NEWSAPI_KEY, NEWSAPI_URL,
    GNEWS_API_KEY, GNEWS_URL,
    NEWSDATA_API_KEY, NEWSDATA_URL,
    GUARDIAN_API_KEY, GUARDIAN_URL,
    NEWSCATCHER_API_KEY, NEWSCATCHER_URL,
    MEDIASTACK_API_KEY, MEDIASTACK_URL,
    CURRENTS_API_KEY, CURRENTS_URL,
    NEWS_PROVIDERS, DEFAULT_NEWS_PROVIDER,
    MAX_ARTICLES_PER_RUN
)

logger = logging.getLogger(__name__)

CATEGORY_MAP = {
    "general": "general",
    "business": "business",
    "entertainment": "entertainment",
    "health": "health",
    "science": "science",
    "sports": "sports",
    "technology": "technology",
}


def normalize_article(article: Dict, provider: str) -> Dict:
    """Normalize article from any provider to a common format"""
    normalized = {
        "title": "",
        "description": "",
        "content": "",
        "url": "",
        "source": {"name": provider},
        "publishedAt": "",
        "urlToImage": "",
        "author": "",
    }

    if provider == "newsapi":
        normalized["title"] = article.get("title", "")
        normalized["description"] = article.get("description", "")
        normalized["content"] = article.get("content", "")
        normalized["url"] = article.get("url", "")
        normalized["source"] = article.get("source", {"name": "NewsAPI"})
        normalized["publishedAt"] = article.get("publishedAt", "")
        normalized["urlToImage"] = article.get("urlToImage", "")
        normalized["author"] = article.get("author", "")

    elif provider == "gnews":
        normalized["title"] = article.get("title", "")
        normalized["description"] = article.get("description", "")
        normalized["content"] = article.get("content", "")
        normalized["url"] = article.get("url", "")
        normalized["source"] = {"name": article.get("source", {}).get("name", article.get("source", {}).get("title", "GNews"))}
        if isinstance(article.get("source"), str):
            normalized["source"] = {"name": article["source"]}
        normalized["publishedAt"] = article.get("publishedAt", article.get("published_at", ""))
        normalized["urlToImage"] = article.get("image", "")
        normalized["author"] = article.get("author", "")

    elif provider == "newsdata":
        normalized["title"] = article.get("title", "")
        normalized["description"] = article.get("description", "")
        normalized["content"] = article.get("content", "")
        normalized["url"] = article.get("link", article.get("url", ""))
        normalized["source"] = {"name": article.get("source_id", article.get("source", "NewsData"))}
        normalized["publishedAt"] = article.get("pubDate", article.get("publishedAt", ""))
        normalized["urlToImage"] = article.get("image_url", "")
        normalized["author"] = article.get("creator", [""])[0] if isinstance(article.get("creator"), list) else article.get("creator", "")

    elif provider == "guardian":
        fields = article.get("fields", {})
        normalized["title"] = article.get("webTitle", "")
        normalized["description"] = fields.get("trailText", "")
        normalized["content"] = fields.get("bodyText", fields.get("standfirst", ""))
        normalized["url"] = article.get("webUrl", "")
        normalized["source"] = {"name": "The Guardian"}
        normalized["publishedAt"] = article.get("webPublicationDate", "")
        normalized["urlToImage"] = fields.get("thumbnail", "")
        normalized["author"] = fields.get("byline", "")

    elif provider == "newscatcher":
        normalized["title"] = article.get("title", "")
        normalized["description"] = article.get("summary", article.get("excerpt", ""))
        normalized["content"] = article.get("content", article.get("summary", ""))
        normalized["url"] = article.get("link", article.get("url", ""))
        normalized["source"] = {"name": article.get("clean_url", article.get("rights", "NewsCatcher"))}
        normalized["publishedAt"] = article.get("published_date", article.get("published_at", ""))
        normalized["urlToImage"] = article.get("media", article.get("image_url", ""))
        normalized["author"] = article.get("author", "")

    elif provider == "mediastack":
        normalized["title"] = article.get("title", "")
        normalized["description"] = article.get("description", "")
        normalized["content"] = article.get("content", "")
        normalized["url"] = article.get("url", "")
        normalized["source"] = {"name": article.get("source", "Mediastack")}
        normalized["publishedAt"] = article.get("published_at", "")
        normalized["urlToImage"] = article.get("image", "")
        normalized["author"] = article.get("author", "")

    elif provider == "currents":
        normalized["title"] = article.get("title", "")
        normalized["description"] = article.get("description", "")
        normalized["content"] = article.get("content", article.get("description", ""))
        normalized["url"] = article.get("url", "")
        normalized["source"] = {"name": article.get("source", article.get("source_name", "Currents"))}
        if isinstance(article.get("source"), dict):
            normalized["source"] = article["source"]
        normalized["publishedAt"] = article.get("publishedAt", article.get("published_at", ""))
        normalized["urlToImage"] = article.get("image", article.get("urlToImage", ""))
        normalized["author"] = article.get("author", "")

    return normalized


def get_provider_key(provider: str) -> str:
    keys = {
        "newsapi": NEWSAPI_KEY,
        "gnews": GNEWS_API_KEY,
        "newsdata": NEWSDATA_API_KEY,
        "guardian": GUARDIAN_API_KEY,
        "newscatcher": NEWSCATCHER_API_KEY,
        "mediastack": MEDIASTACK_API_KEY,
        "currents": CURRENTS_API_KEY,
    }
    return keys.get(provider, "")


class NewsAPIClient:
    """Unified news API client supporting multiple providers"""

    def __init__(self, provider: str = DEFAULT_NEWS_PROVIDER):
        self.provider = provider
        self.api_key = get_provider_key(provider)

    def fetch_news(self, category: str = "general", max_results: int = MAX_ARTICLES_PER_RUN, query: str = None) -> List[Dict]:
        fetchers = {
            "newsapi": self._fetch_newsapi,
            "gnews": self._fetch_gnews,
            "newsdata": self._fetch_newsdata,
            "guardian": self._fetch_guardian,
            "newscatcher": self._fetch_newscatcher,
            "mediastack": self._fetch_mediastack,
            "currents": self._fetch_currents,
        }
        fetcher = fetchers.get(self.provider)
        if not fetcher:
            logger.error(f"Unknown provider: {self.provider}")
            return []
        try:
            articles = fetcher(category, max_results, query)
            logger.info(f"Fetched {len(articles)} articles from {NEWS_PROVIDERS.get(self.provider, self.provider)}")
            return articles
        except Exception as e:
            logger.error(f"Error fetching from {self.provider}: {e}")
            return []

    def _fetch_newsapi(self, category: str, max_results: int, query: str = None) -> List[Dict]:
        url = f"{NEWSAPI_URL}/top-headlines"
        params = {
            "category": category,
            "apiKey": self.api_key,
            "pageSize": max_results,
            "language": "en",
        }
        if query:
            params["q"] = query
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        if data.get("status") == "ok":
            return [normalize_article(a, "newsapi") for a in data.get("articles", [])]
        return []

    def _fetch_gnews(self, category: str, max_results: int, query: str = None) -> List[Dict]:
        topic_map = {
            "general": "general", "business": "business",
            "entertainment": "entertainment", "health": "health",
            "science": "science", "sports": "sports",
            "technology": "tech",
        }
        topic = topic_map.get(category, "general")
        url = f"{GNEWS_URL}/top-headlines"
        params = {
            "token": self.api_key,
            "topic": topic,
            "max": max_results,
            "lang": "en",
        }
        if query:
            params["q"] = query
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        return [normalize_article(a, "gnews") for a in data.get("articles", [])]

    def _fetch_newsdata(self, category: str, max_results: int, query: str = None) -> List[Dict]:
        category_map = {
            "general": "general", "business": "business",
            "entertainment": "entertainment", "health": "health",
            "science": "science", "sports": "sports",
            "technology": "technology",
        }
        cat = category_map.get(category, "general")
        url = f"{NEWSDATA_URL}/news"
        params = {
            "apikey": self.api_key,
            "category": cat,
            "language": "en",
            "size": min(max_results, 50),
        }
        if query:
            params["q"] = query
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        return [normalize_article(a, "newsdata") for a in data.get("results", [])]

    def _fetch_guardian(self, category: str, max_results: int, query: str = None) -> List[Dict]:
        section_map = {
            "general": "", "business": "business",
            "entertainment": "culture", "health": "society",
            "science": "science", "sports": "sport",
            "technology": "technology",
        }
        section = section_map.get(category, "")
        url = f"{GUARDIAN_URL}/search"
        params = {
            "api-key": self.api_key,
            "section": section if section else None,
            "page-size": max_results,
            "show-fields": "all",
            "order-by": "newest",
        }
        if query:
            params["q"] = query
        params = {k: v for k, v in params.items() if v is not None}
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        return [normalize_article(a, "guardian") for a in data.get("response", {}).get("results", [])]

    def _fetch_newscatcher(self, category: str, max_results: int, query: str = None) -> List[Dict]:
        url = f"{NEWSCATCHER_URL}/latest_headlines"
        params = {
            "api_key": self.api_key,
            "topic": category,
            "lang": "en",
            "page_size": max_results,
        }
        if query:
            params["q"] = query
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        return [normalize_article(a, "newscatcher") for a in data.get("articles", [])]

    def _fetch_mediastack(self, category: str, max_results: int, query: str = None) -> List[Dict]:
        category_map = {
            "general": "general", "business": "business",
            "entertainment": "entertainment", "health": "health",
            "science": "science", "sports": "sports",
            "technology": "technology",
        }
        cat = category_map.get(category, "general")
        url = f"{MEDIASTACK_URL}/news"
        params = {
            "access_key": self.api_key,
            "categories": cat,
            "languages": "en",
            "limit": min(max_results, 100),
        }
        if query:
            params["search"] = query
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        return [normalize_article(a, "mediastack") for a in data.get("data", [])]

    def _fetch_currents(self, category: str, max_results: int, query: str = None) -> List[Dict]:
        category_map = {
            "general": "", "business": "business",
            "entertainment": "entertainment", "health": "health",
            "science": "science", "sports": "sports",
            "technology": "technology",
        }
        cat = category_map.get(category, "")
        url = f"{CURRENTS_URL}/latest-news"
        params = {
            "apiKey": self.api_key,
            "category": cat if cat else None,
            "language": "en",
            "page_size": max_results,
        }
        if query:
            params["keywords"] = query
        params = {k: v for k, v in params.items() if v is not None}
        response = requests.get(url, params=params, timeout=15)
        response.raise_for_status()
        data = response.json()
        return [normalize_article(a, "currents") for a in data.get("news", [])]
