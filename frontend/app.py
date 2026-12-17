# frontend/app.py
import streamlit as st
import requests

# --- Page config ---
st.set_page_config(
    page_title="Privacy-First News Summarizer",
    page_icon="📰",
    layout="centered"
)

API_URL = "http://localhost:8000"  # Change this to your cloud URL later

# --- Keyboard shortcut support ---
st.markdown("""
<script>
document.addEventListener('keydown', function(e) {
    if (e.ctrlKey && e.key === 'Enter') {
        e.preventDefault();
        // Simulate button click (Streamlit limitation - workaround)
        let button = document.querySelector('button[kind="primary"]');
        if (button) button.click();
    }
});
</script>
""", unsafe_allow_html=True)

# --- Header ---
st.title("📰 Privacy-First News Summarizer")
st.markdown("""
> No login. No cookies. No tracking. Your request is processed and immediately forgotten.
""")
st.divider()

# --- Tab layout ---
tab1, tab2, tab3 = st.tabs(["🔗 Summarize URL", "📡 Browse Feed", "🔍 Check Headline"])

# Tab 1: Summarize any URL
with tab1:
    st.subheader("Summarize a news article")
    url = st.text_input("Paste article URL here", placeholder="https://www.bbc.com/news/...", help="Tip: Press Ctrl+Enter to submit")
    
    # Summary length selector
    col1, col2 = st.columns([3, 1])
    with col1:
        pass  # url input is full width
    with col2:
        summary_length = st.selectbox("Length", ["Short", "Medium", "Long"], index=1, help="Choose summary length")
    
    if st.button("Summarize", type="primary", key="summarize_btn"):
        if url:
            with st.spinner("Fetching and summarizing... (may take 20–30 sec)"):
                try:
                    response = requests.post(
                        f"{API_URL}/summarize",
                        json={
                            "url": url,
                            "summary_length": summary_length.lower()
                        },
                        timeout=300
                    )
                    data = response.json()

                    if response.status_code == 200:
                        st.success("Done!")
                        
                        # Cache indicator
                        if data.get("from_cache"):
                            st.info("⚡ Loaded from cache (instant!)")
                        
                        # Clickbait badge
                        score = data["clickbait"]["score"]
                        label = data["clickbait"]["label"]
                        color = "🔴" if label == "Clickbait" else "🟢"
                        st.metric("Clickbait score", f"{score:.0%}", label)
                        st.markdown(f"{color} **{label}**")
                        
                        st.divider()
                        st.subheader("Summary")
                        st.write(data["summary"])
                        
                        st.caption(f"Source: {data['source_url']}")
                        st.caption(f"🔒 {data['privacy_note']}")
                    else:
                        st.error(data.get("detail", "Something went wrong."))
                except Exception as e:
                    st.error(f"Could not connect to backend: {e}")
        else:      
            st.warning("Please paste a URL first.")

# Tab 2: Browse RSS feed
with tab2:
    st.subheader("Browse latest news")
    source = st.selectbox("Choose source", [
        "BBC", "Al Jazeera", "AP News", "CNN", 
        "NDTV", "The Guardian", "New York Times", 
        "Times of India", "Wall Street Journal"
    ])
    
    if st.button("Load Feed"):
        with st.spinner("Loading..."):
            try:
                response = requests.get(f"{API_URL}/feed?source={source}&max_articles=8")
                data = response.json()
                
                for article in data["articles"]:
                    st.markdown(f"**{article['title']}**")
                    st.caption(article["snippet"])
                    st.markdown(f"[Read full article →]({article['link']})")
                    st.divider()
            except Exception as e:
                st.error(f"Could not connect to backend: {e}")

# Tab 3: Quick clickbait check
with tab3:
    st.subheader("Check if a headline is clickbait")
    headline = st.text_input("Type or paste a headline")
    
    if st.button("Check"):
        if headline:
            try:
                response = requests.get(
                    f"{API_URL}/check_clickbait",
                    params={"headline": headline}
                )
                data = response.json()
                score = data["score"]
                label = data["label"]
                
                color = "red" if label == "Clickbait" else "green"
                st.markdown(f"**Result: :{color}[{label}]**")
                st.progress(score, text=f"Clickbait score: {score:.0%}")
            except Exception as e:
                st.error(f"Could not connect to backend: {e}")
        else:
            st.warning("Please enter a headline.")

st.divider()
st.caption("🔒 This tool is fully privacy-preserving. No user data is stored or transmitted.")