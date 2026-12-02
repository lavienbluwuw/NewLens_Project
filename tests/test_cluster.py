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



def _six_articles():
    from core.ingest import parse_pasted
    return parse_pasted(
        "Gempa guncang Cianjur\nGempa mengguncang Cianjur. Warga keluar rumah. BNPB mendirikan tenda pengungsian.\n---\n"
        "Gempa susulan\nGempa susulan terjadi di Cianjur. Warga bertahan di tenda pengungsian.\n---\n"
        "KPK tahan pejabat\nKPK menahan pejabat dalam kasus korupsi proyek jalan.\n---\n"
        "Sidang korupsi\nSidang kasus korupsi proyek jalan dimulai di pengadilan tipikor.\n---\n"
        "Kereta cepat tambah jadwal\nKereta cepat menambah jadwal. Penumpang meningkat selama libur sekolah.\n---\n"
        "Tol baru dibuka\nJalan tol baru dibuka. Pengguna tol mendapat potongan tarif."
    )


def test_labels_use_keywords_when_no_top_keyword_is_a_theme_word():
    import numpy as np
    labels = [g.label for g in label_clusters(_six_articles(), np.array([0, 0, 1, 1, 2, 2]))]
    assert labels[0].startswith("gempa") and "korupsi" in labels[1] and "tol" in labels[2]
    assert "Umum" not in labels and "Pendidikan" not in labels
    assert len(set(labels)) == 3


def test_theme_kept_when_top_keyword_is_theme_word_and_shared_theme_is_distinguished():
    import numpy as np
    from core.models import Article
    articles = [
        Article(1, "text", "Timnas menang", "Timnas menang dua gol. Timnas tampil disiplin di pertandingan."),
        Article(2, "text", "Atlet silat", "Atlet silat meraih medali. Pencak silat berjaya di kejuaraan."),
    ]
    labels = [g.label for g in label_clusters(articles, np.array([0, 1]))]
    assert all(label.startswith("Olahraga · ") for label in labels) and labels[0] != labels[1]
