from pathlib import Path
from collections import Counter
from datetime import date
from urllib.parse import urlsplit

from core.ingest import parse_csv
from core.textutils import split_sentences


def test_demo_contains_traceable_articles_for_each_topic():
    path = Path(__file__).resolve().parents[1] / "data" / "sample_news.csv"
    articles = parse_csv(path.read_bytes())
    assert Counter(a.topic_actual for a in articles) == {
        "Ekonomi": 10, "Kesehatan": 10, "Olahraga": 10,
    }
    assert len({a.url for a in articles}) == len({a.text for a in articles}) == 30
    for a in articles:
        assert a.status == "ok" and a.title.strip()
        assert a.source_name and a.author and a.license
        assert date.fromisoformat(a.published_date)
        assert urlsplit(a.url).scheme in {"http", "https"} and urlsplit(a.url).hostname
        assert urlsplit(a.license_url).scheme in {"http", "https"}
    assert any(len(split_sentences(a.text)) >= 12 for a in articles)
