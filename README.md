# Privacy-First News Summarizer

**Get the story without the clickbait, clutter, or tracking.**

Reading the news online has become exhausting—between sensational headlines, pop-ups, and endless filler paragraphs, it takes way too long just to find out what actually happened. I built **Privacy-First News Summarizer** to fix that. It’s a local full-stack Python app that grabs articles, clears out the junk, flags clickbait, and gives you a straight-to-the-point summary without sending your reading habits off to third-party trackers.

## What It Does
- **Cleans up messy articles:** Fetches the news link and strips away the webpage clutter so you only get the actual story.
- **Calls out clickbait:** Checks headlines to flag overly dramatic or misleading titles before you waste time reading.
- **Summarizes the key points:** Condenses long articles into a quick, readable summary.
- **Keeps things modular:** Runs a FastAPI backend (`localhost:8000`) that cleanly separates article fetching, clickbait detection, and summarization.
- **Simple, fast UI:** A clean Streamlit frontend with a `Ctrl + Enter` shortcut so you can summarize articles without even touching your mouse.

## How It’s Built
- **Backend:** Python, FastAPI, Uvicorn
- **Frontend:** Streamlit, Requests
- **Tools:** VS Code, Git

```text
news_summarizer/
├── backend/
│   ├── main.py               # FastAPI server & API routes
│   ├── news_fetcher.py       # Article fetching & text cleaning
│   ├── summarizer.py         # Text summarization logic
│   └── clickbait_detector.py # Headline clickbait detection
└── frontend/
    └── app.py                # Streamlit web interface