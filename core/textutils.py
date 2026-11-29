import re

def split_sentences(text: str) -> list[str]:
    """Pisahkan pada batas kalimat sambil mempertahankan teks asli."""
    parts, start = [], 0
    for match in re.finditer(r'(?<=[.!?])\s+', text):
        candidate = text[start:match.start()].strip()
        if re.search(r'\b(?:dr|drs|no|rp|prof|sdr)\.$', candidate, re.I):
            continue
        if candidate:
            parts.append(candidate)
        start = match.end()
    tail = text[start:].strip()
    return parts + ([tail] if tail else [])

def get_stopwords() -> list[str]:
    from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
    words = "di ke dan dari untuk pada bagi dalam yang ini itu dengan oleh akan telah juga sebagai karena dapat menjadi para atau saat adalah agar setelah lebih kepada mereka tersebut serta"
    return sorted(set(words.split()) | set(ENGLISH_STOP_WORDS))
