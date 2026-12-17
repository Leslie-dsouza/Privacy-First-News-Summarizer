# backend/news_fetcher.py
import feedparser
import requests
from bs4 import BeautifulSoup
import re
import nltk

# Download required NLTK data (only runs once)
nltk.download('punkt', quiet=True)
nltk.download('stopwords', quiet=True)

# List of RSS feeds we'll use (all free and legal)
RSS_FEEDS = {
    "BBC": "http://feeds.bbci.co.uk/news/rss.xml",
    "Al Jazeera": "https://www.aljazeera.com/xml/rss/all.xml",
    "AP News": "https://apnews.com/hub/ap-top-news/feed",
    "CNN": "http://feeds.cnn.com/rss/edition.rss",
    "NDTV": "https://feeds.ndtv.com/ndtv/latest",
    "The Guardian": "https://www.theguardian.com/international/rss",
    "New York Times": "https://feeds.nytimes.com/services/xml/rss/nyt/World.xml",
    "Times of India": "https://timesofindia.indiatimes.com/rssfeeds/-2128936835.cms",
    "Wall Street Journal": "https://feeds.wsj.com/xml/rss/3_7085.xml",
}

def fetch_articles(source="BBC", max_articles=10):
    """
    Fetches articles from an RSS feed.
    Returns a list of dicts with title, link, and summary.
    NO data is stored — only returned to caller.
    """
    url = RSS_FEEDS.get(source, RSS_FEEDS["BBC"])
    feed = feedparser.parse(url)

    articles = []
    for entry in feed.entries[:max_articles]:
        articles.append({
            "title": entry.get("title", "No title"),
            "link": entry.get("link", ""),
            "snippet": entry.get("summary", ""),  # short RSS preview
        })
    return articles


def fetch_article_text(url):
    """
    Given a URL, fetches the full article text.
    Cleans HTML tags and returns plain text only.
    """
    try:
        headers = {"User-Agent": "Mozilla/5.0"}  # Polite browser header
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        # Remove ads, nav, footer junk
        for tag in soup(["script", "style", "nav", "footer", "header", "aside"]):
            tag.decompose()

        # Get all paragraph text
        paragraphs = soup.find_all("p")
        text = " ".join([p.get_text() for p in paragraphs])

        return clean_text(text)
    except Exception as e:
        return f"Error fetching article: {str(e)}"


def clean_text(text):
    """
    Basic text cleaning — removes extra spaces, special chars, etc.
    This is your 'text preprocessing' step (Step 4 of your project).
    """
    text = text.lower()                          # Lowercase everything
    text = re.sub(r'\s+', ' ', text)             # Remove extra whitespace
    text = re.sub(r'[^\w\s\.\,\!\?]', '', text)  # Keep only normal chars
    text = text.strip()
    return text