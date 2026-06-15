"""News and feed fetching service.

Uses:
  - feedparser for RSS (always available, no key needed)
  - NewsAPI for structured search (requires NEWS_API_KEY)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

import feedparser
import requests
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Optional
from config import NEWS_API_KEY

# ── RSS Feed Definitions ──────────────────────────────────────────────────────

SAUDI_FEEDS = [
    ("Arab News",        "https://www.arabnews.com/rss.xml"),
    ("Saudi Gazette",    "https://saudigazette.com.sa/rss.xml"),
    ("Argaam",           "https://www.argaam.com/en/rss"),
    ("Al-Monitor Gulf",  "https://www.al-monitor.com/rss/gulf.xml"),
]

TECH_AI_FEEDS = [
    ("TechCrunch AI",    "https://techcrunch.com/category/artificial-intelligence/feed/"),
    ("VentureBeat AI",   "https://venturebeat.com/category/ai/feed/"),
    ("MIT Tech Review",  "https://www.technologyreview.com/feed/"),
    ("The Information",  "https://www.theinformation.com/feed"),
]

STARTUP_FEEDS = [
    ("TechCrunch Startups", "https://techcrunch.com/category/startups/feed/"),
    ("Crunchbase News",     "https://news.crunchbase.com/feed/"),
    ("SaaStr",              "https://www.saastr.com/feed/"),
]


# ── Helpers ───────────────────────────────────────────────────────────────────

def _parse_feed(url: str, source_name: str, max_items: int = 10) -> List[Dict]:
    """Parse a single RSS feed, return a list of article dicts."""
    articles = []
    try:
        feed = feedparser.parse(url)
        for entry in feed.entries[:max_items]:
            published = None
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                published = datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
            articles.append({
                "title": getattr(entry, "title", ""),
                "summary": getattr(entry, "summary", "")[:500],
                "url": getattr(entry, "link", ""),
                "source": source_name,
                "published": published.isoformat() if published else None,
            })
    except Exception:
        pass
    return articles


def _filter_recent(articles: List[Dict], days: int = 2) -> List[Dict]:
    """Keep only articles published within the last `days` days."""
    cutoff = datetime.now(timezone.utc) - timedelta(days=days)
    result = []
    for a in articles:
        if a.get("published"):
            try:
                pub = datetime.fromisoformat(a["published"])
                if pub >= cutoff:
                    result.append(a)
                    continue
            except Exception:
                pass
        result.append(a)  # keep if no date (better safe than missing)
    return result


# ── Public API ────────────────────────────────────────────────────────────────

def get_saudi_news(max_per_feed: int = 8) -> List[Dict]:
    """Fetch recent Saudi / GCC news from RSS feeds."""
    articles = []
    for name, url in SAUDI_FEEDS:
        articles.extend(_parse_feed(url, name, max_per_feed))
    return _filter_recent(articles, days=3)


def get_tech_ai_news(max_per_feed: int = 8) -> List[Dict]:
    """Fetch recent AI / tech news from RSS feeds."""
    articles = []
    for name, url in TECH_AI_FEEDS:
        articles.extend(_parse_feed(url, name, max_per_feed))
    return _filter_recent(articles, days=2)


def get_startup_funding_news(max_per_feed: int = 8) -> List[Dict]:
    """Fetch recent startup / funding news."""
    articles = []
    for name, url in STARTUP_FEEDS:
        articles.extend(_parse_feed(url, name, max_per_feed))
    return _filter_recent(articles, days=2)


def search_newsapi(query: str, days_back: int = 3, max_results: int = 20) -> List[Dict]:
    """Search NewsAPI for a specific query. Returns [] if key not configured."""
    if not NEWS_API_KEY:
        return []
    from_date = (datetime.now(timezone.utc) - timedelta(days=days_back)).strftime("%Y-%m-%d")
    try:
        resp = requests.get(
            "https://newsapi.org/v2/everything",
            params={
                "q": query,
                "from": from_date,
                "sortBy": "relevancy",
                "pageSize": max_results,
                "language": "en",
                "apiKey": NEWS_API_KEY,
            },
            timeout=10,
        )
        data = resp.json()
        articles = []
        for a in data.get("articles", []):
            articles.append({
                "title": a.get("title", ""),
                "summary": a.get("description", "")[:500],
                "url": a.get("url", ""),
                "source": a.get("source", {}).get("name", "NewsAPI"),
                "published": a.get("publishedAt"),
            })
        return articles
    except Exception:
        return []


def get_saudi_ai_signals() -> List[Dict]:
    """Combined Saudi + AI enterprise signals."""
    rss = get_saudi_news()
    api = search_newsapi(
        "Saudi Arabia AI enterprise technology Vision 2030 digital transformation",
        days_back=3,
    )
    seen = set()
    combined = []
    for a in rss + api:
        key = a.get("title", "")[:80]
        if key and key not in seen:
            seen.add(key)
            combined.append(a)
    return combined[:30]


def get_partner_intelligence_signals() -> List[Dict]:
    """Combined startup / AI company signals for partner tracking."""
    rss = get_tech_ai_news() + get_startup_funding_news()
    api = search_newsapi(
        "AI company funding GCC MENA Middle East enterprise partnership Series",
        days_back=3,
    )
    seen = set()
    combined = []
    for a in rss + api:
        key = a.get("title", "")[:80]
        if key and key not in seen:
            seen.add(key)
            combined.append(a)
    return combined[:40]


def get_all_signals_for_ceo() -> Dict:
    """Aggregate all signals for the CEO brief."""
    return {
        "saudi_news": get_saudi_ai_signals()[:15],
        "tech_ai_news": get_tech_ai_news()[:10],
        "partner_news": get_startup_funding_news()[:10],
    }
