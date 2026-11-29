from core.models import Article

def test_independent_defaults():
    a, b = [Article(i, "text", "Judul", "Isi.") for i in range(2)]
    a.summary.append("Isi.")
    assert b.summary == [] and b.status == "ok" and b.cluster_id is None
