from collections import Counter

import pandas as pd

from .models import Article, Cluster


def topic_counts(articles: list[Article], groups: list[Cluster]) -> pd.DataFrame:
    """Hitung topik acuan artikel valid setelah kelompok terbentuk."""
    topics = {a.id: a.topic_actual for a in articles if a.status == "ok" and a.topic_actual}
    rows = [
        Counter(topics[idx] for idx in group.article_ids if idx in topics)
        for group in groups
    ]
    names = pd.Index([f"{g.id + 1} · {g.label}" for g in groups], name="Kelompok")
    return pd.DataFrame(rows, index=names).fillna(0).astype(int).sort_index(axis=1)
