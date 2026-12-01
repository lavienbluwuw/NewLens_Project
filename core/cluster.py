import numpy as np
from sklearn.cluster import KMeans, kmeans_plusplus
from sklearn.preprocessing import normalize
from sklearn.metrics import silhouette_score
from sklearn.feature_extraction.text import CountVectorizer
from .config import K_RANGE, SEED
from .models import Article, Cluster
from .textutils import get_stopwords

THEME_TERMS = {
    "Ekonomi": set("ekonomi perekonomian inflasi investasi rupiah saham pasar perdagangan ekspor impor harga pertumbuhan anggaran komoditas upah pengangguran bisnis usaha".split()),
    "Kesehatan": set("kesehatan imunisasi vaksin vaksinasi polio virus pasien dokter obat penyakit gizi malaria tuberkulosis rumahsakit pengobatan medis pandemi".split()),
    "Olahraga": set("olahraga atlet pertandingan turnamen sepak sepakbola timnas klub gol medali juara olimpiade paralimpiade silat pencak pelatih kejuaraan kompetisi".split()),
    "Pendidikan": set("pendidikan sekolah siswa murid guru kurikulum beasiswa kampus mahasiswa universitas".split()),
    "Teknologi": set("teknologi perangkat komputer internet digital aplikasi siber robot kecerdasan semikonduktor".split()),
    "Lingkungan": set("lingkungan iklim polusi emisi limbah konservasi sampah hutan banjir satwa".split()),
    "Politik": set("politik pemilu parlemen koalisi partai pemilihan kandidat legislatif oposisi".split()),
    "Budaya": set("budaya seni film musik tari teater sastra museum tradisi festival".split()),
}


def run_kmeans(x: np.ndarray, k: int) -> np.ndarray:
    if not 1 <= k <= len(np.unique(x, axis=0)):
        raise ValueError("Jumlah kelompok melebihi jumlah vektor unik.")
    return KMeans(n_clusters=k, n_init=10, random_state=SEED).fit_predict(x)

def run_spherical_kmeans(x: np.ndarray, k: int, seed: int = SEED) -> np.ndarray:
    """Kelompokkan vektor dengan memaksimalkan kemiripan kosinus."""
    unit = normalize(x)
    if not 1 <= k <= len(np.unique(unit, axis=0)):
        raise ValueError("Jumlah kelompok melebihi jumlah arah vektor unik.")
    rng = np.random.RandomState(seed)
    best_labels = None
    best_score = -np.inf
    for _ in range(10):
        centers, _ = kmeans_plusplus(unit, k, random_state=rng)
        previous = None
        for _ in range(100):
            similarities = unit @ centers.T
            labels = similarities.argmax(axis=1)
            sizes = np.bincount(labels, minlength=k)
            for empty in np.flatnonzero(sizes == 0):
                eligible = np.where(sizes[labels] > 1, similarities.max(axis=1), np.inf)
                index = eligible.argmin()
                sizes[labels[index]] -= 1
                labels[index] = empty
                sizes[empty] += 1
            centers = normalize(np.stack([unit[labels == group].mean(axis=0) for group in range(k)]))
            if np.array_equal(labels, previous):
                break
            previous = labels
        score = (unit * centers[labels]).sum()
        if score > best_score:
            best_score, best_labels = score, labels
    return best_labels


def score_partition(x: np.ndarray, labels: np.ndarray) -> float | None:
    if 1 < len(set(labels)) < len(x):
        return float(silhouette_score(x, labels))
    return None


def representative_articles(x: np.ndarray, articles: list[Article], labels: np.ndarray) -> dict[int, str]:
    titles = {}
    for group in np.unique(labels):
        indices = np.flatnonzero(labels == group)
        members = x[indices]
        distances = np.linalg.norm(members - members.mean(axis=0), axis=1)
        titles[int(group)] = articles[indices[distances.argmin()]].title
    return titles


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
    vocab = CountVectorizer(stop_words=sorted(set(get_stopwords()) | {"tidak", "sudah", "masih", "sebuah"}), token_pattern=r"(?u)\b[^\W\d_]{3,}\b")
    try:
        counts = vocab.fit_transform(corpus).toarray()
    except ValueError:
        return [Cluster(i, "Umum", [], [a.id for a in g]) for i,g in zip(ids,groups)]
    totals = counts.sum(axis=1, keepdims=True)
    weights = counts / np.maximum(totals, 1) * np.log1p(totals.mean() / counts.sum(axis=0))
    terms = vocab.get_feature_names_out()
    theme_columns = {
        theme: [index for index, term in enumerate(terms) if term in indicators]
        for theme, indicators in THEME_TERMS.items()
    }
    clusters = []
    for i, group, row in zip(ids, groups, weights):
        keywords = [str(terms[j]) for j in np.argsort(-row, kind="stable") if row[j]>0][:5]
        theme_scores = {theme: row[columns].sum() for theme, columns in theme_columns.items() if columns}
        theme = max(theme_scores, key=theme_scores.get, default="Umum")
        if not theme_scores.get(theme, 0):
            theme = "Umum"
        clusters.append(Cluster(i, theme, keywords, [a.id for a in group]))
    return clusters
