import os
import json
import time
from datetime import datetime
from typing import Optional, List, Dict
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry
from dotenv import load_dotenv

load_dotenv()


class SearchAgent:
    """
    Search Agent for fetching entertainment news from various sources.
    Handles web search, news aggregation, and data formatting.
    """

    def __init__(self):
        """Initialize the search agent with API keys and configuration."""
        self.newsapi_key = os.getenv("NEWSAPI_KEY")
        self.serper_key = os.getenv("SERPER_KEY")
        self.timeout = 60
        self.max_retries = 2
        self.min_items_required = 7
        self.session = self._create_session()

    def _create_session(self) -> requests.Session:
        """Create a requests session with retry strategy."""
        session = requests.Session()
        retry_strategy = Retry(
            total=self.max_retries,
            backoff_factor=1,
            status_forcelist=[429, 500, 502, 503, 504],
        )
        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        return session

    def search_newsapi(self, topic: str) -> List[Dict]:
        """
        Search using NewsAPI for entertainment news.

        Args:
            topic: The entertainment topic to search for

        Returns:
            List of news articles with formatted data
        """
        if not self.newsapi_key:
            return []

        try:
            url = "https://newsapi.org/v2/everything"
            params = {
                "q": topic,
                "sortBy": "publishedAt",
                "language": "en",
                "apiKey": self.newsapi_key,
                "pageSize": 100,
            }

            response = self.session.get(url, params=params, timeout=self.timeout)
            response.raise_for_status()
            data = response.json()

            articles = []
            if data.get("status") == "ok":
                for article in data.get("articles", []):
                    articles.append(
                        {
                            "headline": article.get("title", ""),
                            "source_name": article.get("source", {}).get("name", "Unknown"),
                            "source_url": article.get("url", ""),
                            "date": self._format_date(article.get("publishedAt", "")),
                            "summary": article.get("description", "")[:200],
                        }
                    )
            return articles
        except Exception as e:
            print(f"NewsAPI error: {e}")
            return []

    def search_serper(self, topic: str) -> List[Dict]:
        """
        Search using Serper API for entertainment news.

        Args:
            topic: The entertainment topic to search for

        Returns:
            List of news articles with formatted data
        """
        if not self.serper_key:
            return []

        try:
            url = "https://google.serper.dev/news"
            headers = {
                "X-API-KEY": self.serper_key,
                "Content-Type": "application/json",
            }
            params = {"q": f"{topic} entertainment news", "num": 100}

            response = self.session.get(
                url, headers=headers, json=params, timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()

            articles = []
            for news_item in data.get("news", []):
                articles.append(
                    {
                        "headline": news_item.get("title", ""),
                        "source_name": news_item.get("source", "Unknown"),
                        "source_url": news_item.get("link", ""),
                        "date": self._format_date(news_item.get("date", "")),
                        "summary": news_item.get("snippet", "")[:200],
                    }
                )
            return articles
        except Exception as e:
            print(f"Serper API error: {e}")
            return []

    def search_google_news(self, topic: str) -> List[Dict]:
        """
        Search Google News using Serper for latest entertainment news.

        Args:
            topic: The entertainment topic to search for

        Returns:
            List of news articles with formatted data
        """
        if not self.serper_key:
            return []

        try:
            url = "https://google.serper.dev/news"
            headers = {
                "X-API-KEY": self.serper_key,
                "Content-Type": "application/json",
            }
            params = {
                "q": topic,
                "num": 100,
                "type": "news",
                "tbs": "qdr:d",  # Last 24 hours
            }

            response = self.session.get(
                url, headers=headers, json=params, timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()

            articles = []
            for news_item in data.get("news", []):
                articles.append(
                    {
                        "headline": news_item.get("title", ""),
                        "source_name": news_item.get("source", "Unknown"),
                        "source_url": news_item.get("link", ""),
                        "date": self._format_date(news_item.get("date", "")),
                        "summary": news_item.get("snippet", "")[:200],
                    }
                )
            return articles
        except Exception as e:
            print(f"Google News error: {e}")
            return []

    def _format_date(self, date_string: str) -> str:
        """
        Convert date string to ISO format.

        Args:
            date_string: Date string in various formats

        Returns:
            ISO formatted date string (YYYY-MM-DD)
        """
        if not date_string:
            return datetime.now().strftime("%Y-%m-%d")

        try:
            # Try ISO format first
            if "T" in date_string:
                dt = datetime.fromisoformat(date_string.replace("Z", "+00:00"))
                return dt.strftime("%Y-%m-%d")

            # Try common formats
            for fmt in [
                "%Y-%m-%d",
                "%d/%m/%Y",
                "%m/%d/%Y",
                "%Y/%m/%d",
            ]:
                try:
                    dt = datetime.strptime(date_string, fmt)
                    return dt.strftime("%Y-%m-%d")
                except ValueError:
                    continue

            return datetime.now().strftime("%Y-%m-%d")
        except Exception:
            return datetime.now().strftime("%Y-%m-%d")

    def _deduplicate_articles(self, articles: List[Dict]) -> List[Dict]:
        """
        Remove duplicate articles based on headline similarity.

        Args:
            articles: List of articles to deduplicate

        Returns:
            List of unique articles
        """
        seen = set()
        unique_articles = []

        for article in articles:
            # Create a normalized key from headline
            headline_key = article["headline"].lower().strip()
            if headline_key not in seen:
                seen.add(headline_key)
                unique_articles.append(article)

        return unique_articles

    def search(self, topic: str, timeout_seconds: Optional[int] = None, max_retries: Optional[int] = None) -> Dict:
        """
        Main search method that fetches news from multiple sources.

        Args:
            topic: Entertainment news topic to search for (3-100 chars)
            timeout_seconds: Optional custom timeout
            max_retries: Optional custom max retries

        Returns:
            Dictionary containing status and list of news articles
        """
        # Validate input
        if not isinstance(topic, str) or len(topic) < 3 or len(topic) > 100:
            return {
                "status": "error",
                "message": "Topic must be 3-100 characters",
                "articles": [],
            }

        # Override defaults if provided
        if timeout_seconds:
            self.timeout = timeout_seconds
        if max_retries:
            self.max_retries = max_retries

        print(f"🔍 Searching for: {topic}")

        all_articles = []
        retry_count = 0

        while len(all_articles) < self.min_items_required and retry_count < self.max_retries:
            # Try multiple sources
            if self.newsapi_key:
                try:
                    articles = self.search_newsapi(topic)
                    all_articles.extend(articles)
                except Exception as e:
                    print(f"NewsAPI retry {retry_count + 1} failed: {e}")

            if self.serper_key:
                try:
                    articles = self.search_serper(topic)
                    all_articles.extend(articles)
                except Exception as e:
                    print(f"Serper retry {retry_count + 1} failed: {e}")

            if self.serper_key:
                try:
                    articles = self.search_google_news(topic)
                    all_articles.extend(articles)
                except Exception as e:
                    print(f"Google News retry {retry_count + 1} failed: {e}")

            if len(all_articles) >= self.min_items_required:
                break

            retry_count += 1
            if retry_count < self.max_retries:
                time.sleep(2 ** retry_count)  # Exponential backoff

        # Deduplicate and sort by date
        unique_articles = self._deduplicate_articles(all_articles)
        unique_articles.sort(
            key=lambda x: x["date"], reverse=True
        )

        # Ensure minimum items
        if len(unique_articles) < self.min_items_required:
            print(
                f"⚠️  Warning: Only found {len(unique_articles)} articles, "
                f"target was {self.min_items_required}"
            )

        return {
            "status": "success" if len(unique_articles) >= self.min_items_required else "partial",
            "topic": topic,
            "total_articles": len(unique_articles),
            "articles": unique_articles[: max(len(unique_articles), 10)],
        }

    def format_output(self, search_result: Dict) -> str:
        """
        Format search results as a numbered list.

        Args:
            search_result: Result from search method

        Returns:
            Formatted string output
        """
        if search_result["status"] == "error":
            return f"❌ Error: {search_result['message']}"

        output = f"\n📰 Entertainment News: {search_result['topic']}\n"
        output += f"📊 Found {search_result['total_articles']} articles\n"
        output += "=" * 80 + "\n\n"

        for idx, article in enumerate(search_result["articles"], 1):
            output += f"{idx}. {article['headline']}\n"
            output += f"   📍 Source: {article['source_name']}\n"
            output += f"   🔗 URL: {article['source_url']}\n"
            output += f"   📅 Date: {article['date']}\n"
            output += f"   📝 Summary: {article['summary']}\n"
            output += "-" * 80 + "\n\n"

        return output


# Example usage
if __name__ == "__main__":
    agent = SearchAgent()

    # Search for entertainment news
    result = agent.search(
        topic="latest movie releases",
        timeout_seconds=60,
        max_retries=2
    )

    # Print formatted output
    formatted_output = agent.format_output(result)
    print(formatted_output)

    # Print JSON for programmatic use
    print("\n📋 JSON Output:")
    print(json.dumps(result, indent=2))
