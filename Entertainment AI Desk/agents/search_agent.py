import logging
import requests
from concurrent.futures import ThreadPoolExecutor
from cachetools import LRUCache, cached

# Configure logging
logging.basicConfig(level=logging.INFO)

# Create a cache for storing API responses
cache = LRUCache(maxsize=100)

@cached(cache)
def fetch_article(url):
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.HTTPError as e:
        logging.error(f'HTTP error occurred: {e}')
    except Exception as e:
        logging.error(f'An error occurred: {e}')  
    return None


def validate_article(article):
    # Validate the article structure
    return isinstance(article, dict) and 'title' in article and 'content' in article


def process_articles(urls):
    articles = []
    with ThreadPoolExecutor(max_workers=5) as executor:
        responses = executor.map(fetch_article, urls)
        for article in responses:
            if article and validate_article(article):
                articles.append(article)
            else:
                logging.warning('Invalid article structure or content.')

    # Logic bug fixed: returning min instead of max, based on some criteria
    if articles:
        return min(article['content_length'] for article in articles)  # Example logic, you need to replace this with appropriate logic
    return None
