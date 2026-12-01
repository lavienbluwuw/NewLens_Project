from html import escape
from pathlib import Path

import pytest
import streamlit as st
from streamlit.testing.v1 import AppTest

from core import embed, ingest
from core.summarize import textrank_summary
from core.textutils import split_sentences


PROJECT = Path(__file__).resolve().parents[1]
UPDATE_MESSAGE = "Klik Proses untuk memperbarui hasil."


@pytest.fixture
def app(monkeypatch):
    # Exercise the real offline pipeline without loading or downloading MiniLM.
    monkeypatch.setattr(embed, "load_model", lambda: None)
    st.cache_resource.clear()
    yield AppTest.from_file(PROJECT / "app.py", default_timeout=60).run()
    st.cache_resource.clear()


def test_demo_can_compare_and_reprocess_with_new_settings(app):
    articles = ingest.parse_csv((PROJECT / "data" / "sample_news.csv").read_bytes())
    long_article = next(a for a in articles if len(split_sentences(a.text)) >= 12)
    before = " ".join(textrank_summary(long_article.text, 3))
    after = " ".join(textrank_summary(long_article.text, 1))

    app.button(key="demo").click().run()
    assert not app.exception
    assert len(app.toggle) == 30
    assert before in [item.value for item in app.markdown]
    table = app.get("html")[0].proto.body
    counts = app.session_state.result["counts"]
    for topic in ["Ekonomi", "Kesehatan", "Olahraga"]:
        assert f"<th>{topic}</th>" in table
        assert counts[topic].sum() == 10

    app.toggle(key=f"original_{long_article.id}").set_value(True).run()
    original = next(item.proto.body for item in app.get("html") if "<mark>" in item.proto.body)
    assert original.replace("<mark>", "").replace("</mark>", "").endswith(
        escape(long_article.text) + "</div>"
    )
    assert original.count("<mark>") == 3
    benchmark = app.session_state.result["benchmark"]
    assert [entry[0] for entry in benchmark] == ["K-means", "Spherical K-means"]
    assert app.session_state.result["benchmark_k"] == 3
    assert all(entry[3].to_numpy().sum() == 30 for entry in benchmark)
    assert len(app.session_state.result["comparison"]) == 2
    assert app.session_state.result["comparison"][1][1] == 3
    assert app.session_state.result["representatives"]
    app.slider(key="summary_length").set_value(1).run()
    assert before in [item.value for item in app.markdown]
    assert any(UPDATE_MESSAGE in item.value for item in [*app.info, *app.warning])
    app.button(key="process").click().run()
    assert not app.exception
    assert len(app.toggle) == 30
    assert after in [item.value for item in app.markdown]
    assert before not in [item.value for item in app.markdown]
    assert all(UPDATE_MESSAGE not in item.value for item in [*app.info, *app.warning])


def test_rejected_article_remains_visible_after_rerun(app):
    app.radio(key="source").set_value("URL, teks, atau CSV").run()
    app.text_area(key="pasted").set_value("Terbaca\nIsi artikel tersedia.\n---\nTanpa isi")
    app.button(key="process").click().run()
    app.slider(key="summary_length").set_value(2).run()
    assert not app.exception
    assert any("1 artikel gagal" in panel.label for panel in app.expander)
    details = "\n".join(item.value for item in [*app.markdown, *app.text, *app.error])
    assert "Tanpa isi" in details and "Isi artikel kosong." in details
    assert not app.get("html")

