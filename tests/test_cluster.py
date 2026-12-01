from pathlib import Path
from core.ingest import parse_csv
from core.embed import embed
from core.cluster import choose_k, run_kmeans, label_clusters

def test_demo_batch():
    articles = parse_csv((Path(__file__).parents[1]/"data/sample_news.csv").read_bytes())
    assert len(articles)>=30 and all(a.status=="ok" for a in articles)
    x, _ = embed([a.title+" "+a.text for a in articles])
    k, scores = choose_k(x)
    groups = label_clusters(articles,run_kmeans(x,k))
    assert k>=3 and k in scores
    assert sorted(i for g in groups for i in g.article_ids)==sorted(a.id for a in articles)


def test_spherical_uses_direction_and_preserves_requested_groups():
    import numpy as np
    from core.cluster import run_spherical_kmeans

    vectors = np.array([[1., 0.], [4., 0.], [0., 2.], [0., 7.]])
    labels = run_spherical_kmeans(vectors, 2)
    assert labels[0] == labels[1]
    assert labels[2] == labels[3]
    assert labels[0] != labels[2]
    np.testing.assert_array_equal(labels, run_spherical_kmeans(vectors, 2))
