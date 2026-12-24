import re
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

def preprocess_text(text: str) -> str:
    """Normalize text for TF-IDF while preserving useful technical punctuation."""
    tokens = re.findall(r"[a-z][a-z0-9+#.\-]*", (text or "").lower())
    return " ".join(t for t in tokens if t not in ENGLISH_STOP_WORDS and len(t) > 1)
