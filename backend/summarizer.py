# backend/summarizer.py
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import re

# Load the DISTILBART summarization model (6x faster than BART, 90% accuracy)
# This is much smaller (~350MB) and faster on CPU
print("Loading summarization model... (first run takes 1-2 minutes)")
model_name = "sshleifer/distilbart-cnn-6-6"  # Fast distilled version
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)
print("Model loaded!")


def summarize_article(text: str, length: str = "medium"):
    """
    Takes article text and returns a clean summary.
    length: "short", "medium", or "long"
    Removes emotional/clickbait language from output.
    """
    # Set length parameters based on user preference
    length_config = {
        "short": {"max_length": 80, "min_length": 30},
        "medium": {"max_length": 150, "min_length": 50},
        "long": {"max_length": 250, "min_length": 100},
    }
    config = length_config.get(length, length_config["medium"])
    
    # BART works best with ~1024 tokens, so trim very long articles
    words = text.split()
    if len(words) > 800:
        text = " ".join(words[:800])

    # Tokenize input
    inputs = tokenizer(text, max_length=1024, truncation=True, return_tensors="pt")
    
    # Generate summary
    summary_ids = model.generate(
        inputs["input_ids"],
        max_length=config["max_length"],
        min_length=config["min_length"],
        num_beams=4,
        early_stopping=True
    )
    
    summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
    
    # Remove emotional words from summary (basic filter)
    emotional_words = ["shocking", "unbelievable", "mind-blowing", 
                       "incredible", "jaw-dropping", "stunning"]
    for word in emotional_words:
        summary = re.sub(word, "", summary, flags=re.IGNORECASE)

    return summary.strip()