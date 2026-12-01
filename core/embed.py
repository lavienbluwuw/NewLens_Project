import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import normalize

from .config import MODEL
from .models import Article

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


def embed_articles(articles: list[Article], model=None) -> tuple[np.ndarray, str]:
    texts = [f"{article.title} {article.text}" for article in articles]
    if model is None or not texts:
        return embed(texts, model)

    paragraphs = [
        [part.strip() for part in re.split(r"\n\s*\n", article.text) if part.strip()]
        or [article.title]
        for article in articles
    ]
    vectors = normalize(np.asarray(model.encode([part for parts in paragraphs for part in parts])))
    boundaries = np.cumsum([len(parts) for parts in paragraphs])[:-1]
    pooled = np.vstack([parts.mean(axis=0) for parts in np.split(vectors, boundaries)])
    return normalize(pooled), "MiniLM (rata-rata paragraf)"



THEME_DESCRIPTIONS = {
    "Ekonomi": "Berita ekonomi, perdagangan, pasar, bisnis, investasi, harga pangan, tenaga kerja, pertumbuhan ekonomi dan kebijakan moneter.",
    "Kesehatan": "Berita kesehatan masyarakat, rumah sakit, dokter, obat, penyakit, imunisasi, vaksinasi dan layanan medis.",
    "Olahraga": "Berita olahraga, atlet, pertandingan, kompetisi, sepak bola, turnamen, pencak silat, olimpiade dan medali.",
}


def assign_themes(articles: list[Article], model=None) -> np.ndarray:
    """Pilih tema terdekat berdasarkan kemiripan isi dengan deskripsi tema."""
    bodies = [article.text for article in articles]
    vectors, _ = embed(bodies + list(THEME_DESCRIPTIONS.values()), model)
    return cosine_similarity(vectors[:len(bodies)], vectors[len(bodies):]).argmax(axis=1)
