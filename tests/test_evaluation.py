from core.evaluation import topic_counts
from core.ingest import parse_csv
from core.models import Cluster


def test_evaluation_counts_valid_members_by_id():
    articles = parse_csv(
        b"text,topic_actual\nsatu, Ekonomi \n,Kesehatan\ntiga,Olahraga\nempat,\nlima,Ekonomi\n"
    )
    groups = [
        Cluster(0, "pasar", [], [5, 1, 3]),
        Cluster(1, "campuran", [], [4, 2]),
    ]
    counts = topic_counts(list(reversed(articles)), groups)
    assert counts.columns.tolist() == ["Ekonomi", "Olahraga"]
    assert counts.loc["1 · pasar"].tolist() == [2, 1]
    assert counts.loc["2 · campuran"].tolist() == [0, 0]


def test_unlabeled_csv_needs_no_evaluation():
    articles = parse_csv(b"title,text\nJudul,Contoh.")
    assert articles[0].topic_actual is None
    assert topic_counts(articles, [Cluster(0, "contoh", [], [1])]).empty
