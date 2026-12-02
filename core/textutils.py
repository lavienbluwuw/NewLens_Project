import re

# Gelar dan singkatan yang selalu diikuti lanjutan kalimat, jadi titiknya bukan akhir kalimat.
_NO_SPLIT = (
    "dr|drs|dra|ir|prof|h|hj|kh|tn|ny|sdr|sdri|bpk|yth|"
    "jl|jln|no|rp|st|kab|kec|kel|prov|hlm|tgl|vol"
)
# Singkatan yang bisa berada di akhir kalimat: dipisah hanya bila kata berikutnya berhuruf kapital.
_MAYBE_END = "dll|dsb|dst|dkk|tsb"

_NO_SPLIT_RE = re.compile(rf"\b(?:{_NO_SPLIT})\.$", re.I)
_MAYBE_END_RE = re.compile(rf"\b(?:{_MAYBE_END})\.$", re.I)
_INITIAL_RE = re.compile(r"(?:^|\s)[A-Z]\.$")                 # inisial nama: "M. Yusuf"
_DOTTED_RE = re.compile(r"(?:\b[A-Za-z]{1,3}\.){2,}$")       # gelar bertitik: "S.H.", "M.Si.", "a.n."

def _is_boundary(candidate: str, following: str) -> bool:
    """Tentukan apakah titik di akhir candidate benar-benar mengakhiri kalimat."""
    if not candidate.endswith("."):
        return True                                           # "?" dan "!" selalu batas
    if _MAYBE_END_RE.search(candidate):
        return following[:1].isupper()
    return not (_NO_SPLIT_RE.search(candidate) or _INITIAL_RE.search(candidate)
                or _DOTTED_RE.search(candidate))

def split_sentences(text: str) -> list[str]:
    """Pisahkan pada batas kalimat sambil mempertahankan teks asli."""
    parts, start = [], 0
    for match in re.finditer(r'(?<=[.!?])\s+', text):
        candidate = text[start:match.start()].strip()
        if not _is_boundary(candidate, text[match.end():]):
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