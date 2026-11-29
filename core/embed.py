import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from .config import MODEL

def load_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL)

def embed(texts: list[str], model=None) -> tuple[np.ndarray, str]:
    if not texts:
        return np.empty((0, 0)), "Tidak ada artikel"
    if model is not None:
        return np.asarray(model.encode(texts)), "MiniLM"
    try:
        x = TfidfVectorizer().fit_transform(texts)
    except ValueError:
        x = TfidfVectorizer(analyzer="char").fit_transform(texts)
    return x.toarray(), "TF-IDF"
