# backend/clickbait_detector.py
import re

# Lightweight clickbait detection using pattern matching (instant!)
# No model loading, runs in milliseconds

# Common clickbait patterns
CLICKBAIT_PATTERNS = [
    r"you won't believe",
    r"this one trick",
    r"shocking",
    r"what happened next",
    r"doctors hate",
    r"celebrities don't want",
    r"you have to see",
    r"unbelievable",
    r"number \d+ will",
    r"this will blow your mind",
    r"jaw-dropping",
    r"incredible",
    r"you didn't know",
    r"mind-blowing",
    r"\d+ things only",
    r"this simple hack",
    r"click here",
]

def detect_clickbait(headline: str):
    """
    Fast pattern-based clickbait detection.
    Returns a dict with:
      - score: float between 0 and 1
      - label: 'Clickbait' or 'Normal News'
    """
    headline_lower = headline.lower().strip()
    
    # Count pattern matches
    matches = 0
    for pattern in CLICKBAIT_PATTERNS:
        if re.search(pattern, headline_lower):
            matches += 1
    
    # Score based on pattern matches
    score = min(matches / len(CLICKBAIT_PATTERNS), 1.0)
    label = "Clickbait" if score > 0.2 else "Normal News"
    
    return {
        "score": round(float(score), 3),
        "label": label
    }