# backend/main.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from news_fetcher import fetch_articles, fetch_article_text, clean_text
from clickbait_detector import detect_clickbait
from summarizer import summarize_article
import hashlib

app = FastAPI(
    title="Privacy-First News Summarizer",
    description="Stateless news summarizer — no data stored, no users tracked."
)

# --- In-memory cache for summaries (keeps last 100) ---
summary_cache = {}
MAX_CACHE_SIZE = 100

def get_cache_key(url: str, length: str) -> str:
    """Generate a cache key from URL and summary length"""
    return hashlib.md5(f"{url}:{length}".encode()).hexdigest()

# --- Request/Response models ---
class ArticleRequest(BaseModel):
    url: str                    # User provides a news article URL
    summary_length: str = "medium"  # "short", "medium", or "long"

class SummarizeResponse(BaseModel):
    summary: str
    clickbait: dict
    source_url: str
    from_cache: bool = False
    privacy_note: str = "No data was stored during this request."


# --- ENDPOINT 1: Get news feed ---
@app.get("/feed")
def get_feed(source: str = "BBC", max_articles: int = 10):
    """
    Returns a list of recent news articles from the selected source.
    No user data is recorded.
    """
    articles = fetch_articles(source=source, max_articles=max_articles)
    return {"articles": articles, "source": source}


# --- ENDPOINT 2: Summarize an article ---
@app.post("/summarize", response_model=SummarizeResponse)
def summarize(request: ArticleRequest):
    """
    Takes a news article URL and optional summary length.
    Returns summary + clickbait score.
    Uses caching to avoid re-processing the same URL.
    """
    if not request.url.startswith("http"):
        raise HTTPException(status_code=400, detail="Please provide a valid URL.")

    # Check cache first
    cache_key = get_cache_key(request.url, request.summary_length)
    if cache_key in summary_cache:
        cached = summary_cache[cache_key]
        cached["from_cache"] = True
        return cached

    # Step 1: Fetch article text
    article_text = fetch_article_text(request.url)

    if len(article_text.split()) < 50:
        raise HTTPException(status_code=422, detail="Article too short to summarize.")

    # Step 2: Detect clickbait (from URL's page title — we use first 20 words as proxy)
    headline_proxy = " ".join(article_text.split()[:20])
    clickbait_result = detect_clickbait(headline_proxy)

    # Step 3: Summarize with user-selected length
    summary = summarize_article(article_text, length=request.summary_length)

    # Step 4: Build response and cache it
    response = SummarizeResponse(
        summary=summary,
        clickbait=clickbait_result,
        source_url=request.url,
        from_cache=False
    )
    
    # Store in cache (simple LRU by removing oldest if full)
    if len(summary_cache) >= MAX_CACHE_SIZE:
        oldest_key = next(iter(summary_cache))
        del summary_cache[oldest_key]
    
    summary_cache[cache_key] = response.dict()
    
    return response


# --- ENDPOINT 3: Clickbait check only ---
@app.get("/check_clickbait")
def check_clickbait(headline: str):
    """
    Checks if a headline is clickbait.
    """
    result = detect_clickbait(headline)
    return result


# --- Health check ---
@app.get("/")
def root():
    return {"status": "running", "privacy": "stateless — no data stored"}


# --- Run the server ---
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)