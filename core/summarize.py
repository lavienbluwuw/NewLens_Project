from .textutils import split_sentences

def apply_length_rule(n: int, slider: int) -> int:
    return min(max(1, slider), 3, max(1, n//4)) if n else 0

def textrank_indices(sentences: list[str], slider: int) -> list[int]:
    """Pilih kalimat berdasarkan PageRank, lalu pulihkan urutan aslinya."""
    length = apply_length_rule(len(sentences), slider)
    if len(sentences) <= 1:
        return list(range(length))
    import networkx as nx
    import numpy as np
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    try:
        vectors = TfidfVectorizer().fit_transform(sentences)
    except ValueError:
        return list(range(length))
    weights = cosine_similarity(vectors)
    np.fill_diagonal(weights, 0)
    scores = nx.pagerank(nx.from_numpy_array(weights), max_iter=500)
    indices = sorted(scores, key=lambda i: (-scores[i], i))[:length]
    return sorted(indices)


def textrank_summary(text: str, slider: int) -> list[str]:
    sentences = split_sentences(text)
    return [sentences[i] for i in textrank_indices(sentences, slider)]
