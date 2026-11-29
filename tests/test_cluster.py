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
