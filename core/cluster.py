import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.feature_extraction.text import CountVectorizer
from .config import K_RANGE, SEED
from .models import Article, Cluster
from .textutils import get_stopwords

def run_kmeans(x: np.ndarray, k: int) -> np.ndarray:
    if not 1 <= k <= len(np.unique(x, axis=0)):
        raise ValueError("Jumlah kelompok melebihi jumlah vektor unik.")
    return KMeans(n_clusters=k, n_init=10, random_state=SEED).fit_predict(x)

def choose_k(x: np.ndarray) -> tuple[int, dict[int, float]]:
    scores = {}
    unique = len(np.unique(x, axis=0))
    for k in K_RANGE:
        if k < len(x) and k <= unique:
            labels = run_kmeans(x, k)
            if 1 < len(set(labels)) < len(x):
                scores[k] = float(silhouette_score(x, labels))
    return (max(scores, key=scores.get) if scores else min(3, unique)), scores

def label_clusters(articles: list[Article], labels: np.ndarray) -> list[Cluster]:
    ids = sorted(set(map(int, labels)))
    groups = [[a for a, j in zip(articles, labels, strict=True) if j == i] for i in ids]
    corpus = [" ".join(a.title+" "+a.text for a in group) for group in groups]
    vocab = CountVectorizer(stop_words=get_stopwords())
    try:
        counts = vocab.fit_transform(corpus).toarray()
    except ValueError:
        return [Cluster(i, f"Kelompok {i+1}", [], [a.id for a in g]) for i,g in zip(ids,groups)]
    totals = counts.sum(axis=1, keepdims=True)
    weights = counts / np.maximum(totals, 1) * np.log1p(totals.mean() / counts.sum(axis=0))
    terms = vocab.get_feature_names_out()
    clusters = []
    for i, group, row in zip(ids, groups, weights):
        keywords = [str(terms[j]) for j in np.argsort(-row, kind="stable") if row[j]>0][:5]
        clusters.append(Cluster(i, " · ".join(keywords[:3]) or f"Kelompok {i+1}", keywords, [a.id for a in group]))
    return clusters
