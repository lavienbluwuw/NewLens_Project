import csv
import io
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
import numpy as np

import streamlit as st
from dotenv import load_dotenv

from core import cluster, embed, ingest, viz
from core.evaluation import topic_ari, topic_counts
from core.models import Article
from core.summarize import textrank_indices
from core.textutils import split_sentences


ROOT = Path(__file__).resolve().parent
SAMPLE_PATH = ROOT / "data" / "sample_news.csv"
SAMPLE = "30 berita contoh"
CUSTOM = "URL, teks, atau CSV"
MONTHS = "Jan Feb Mar Apr Mei Jun Jul Agu Sep Okt Nov Des".split()


@st.cache_resource
def model_resource():
    try:
        return embed.load_model()
    except (OSError, ImportError, RuntimeError, ValueError):
        return None


def safe_link(label: str, url: str | None) -> str:
    """Tampilkan tautan HTTP(S) atau label teks biasa untuk URL lain."""
    text = escape(label)
    if not url:
        return text
    try:
        parts = urlsplit(url)
        if parts.scheme not in {"http", "https"} or not parts.hostname:
            return text
    except ValueError:
        return text
    return f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{text}</a>'


def display_date(value: str | None) -> str:
    if not value:
        return ""
    try:
        day = date.fromisoformat(value[:10])
    except ValueError:
        return value
    return f"{day.day} {MONTHS[day.month - 1]} {day.year}"


def article_credits(article: Article) -> str:
    """Bangun atribusi dari metadata artikel yang tersedia."""
    parts = []
    source = getattr(article, "source_name", None)
    if source or article.url:
        parts.append(safe_link(source or "Buka sumber", article.url))
    published = display_date(getattr(article, "published_date", None))
    if published:
        parts.append(escape(published))
    if author := getattr(article, "author", None):
        parts.append("Oleh " + escape(author))
    if translator := getattr(article, "translator", None):
        parts.append("Diterjemahkan oleh " + escape(translator))
    if license_name := getattr(article, "license", None):
        parts.append(safe_link(license_name, getattr(article, "license_url", None)))
    return " · ".join(parts)


def show_collection_preview(data: bytes) -> None:
    articles = ingest.parse_csv(data)
    if not articles:
        return
    cards = []
    for i in sorted({0, len(articles) // 3, 2 * len(articles) // 3}):
        article = articles[i]
        publisher = getattr(article, "source_name", None)
        published = display_date(getattr(article, "published_date", None))
        byline = " · ".join(escape(s) for s in [publisher, published] if s)
        cards.append(
            f'<article><div class="nl-publisher">{byline}</div>'
            f'<div class="nl-headline">{safe_link(article.title, article.url)}</div></article>'
        )
    st.markdown(
        '<section class="nl-collection"><h2>Dari arsip berita</h2>'
        f'<div class="nl-cards">{"".join(cards)}</div></section>', unsafe_allow_html=True,
    )


def show_article(article: Article, from_collection: bool, selected_indices: list[int]) -> None:
    st.subheader(article.title)
    credits = article_credits(article)
    if credits:
        st.markdown(f'<div class="nl-credit">{credits}</div>', unsafe_allow_html=True)
    sentences = split_sentences(article.text)
    st.caption(f"{len(article.summary)} dari {len(sentences)} kalimat dipilih TextRank.")
    st.write(" ".join(article.summary))
    if st.toggle("Lihat teks asli", key=f"original_{article.id}"):
        label = "Teks dalam dataset" if from_collection else "Teks masukan"
        st.markdown(f'<div class="nl-original-label">{label}</div>', unsafe_allow_html=True)
        fragments = []
        offset = 0
        for index, sentence in enumerate(sentences):
            start = article.text.index(sentence, offset)
            fragments.append(escape(article.text[offset:start]))
            content = escape(sentence)
            fragments.append(f"<mark>{content}</mark>" if index in selected_indices else content)
            offset = start + len(sentence)
        fragments.append(escape(article.text[offset:]))
        st.html('<div style="white-space:pre-wrap;overflow-wrap:anywhere">' + "".join(fragments) + "</div>")


def show_results(result: dict, pending: bool) -> None:
    articles = result["articles"]
    valid = {a.id: a for a in articles if a.status == "ok"}
    failed = [a for a in articles if a.status == "error"]
    if result["input_error"]:
        st.error(result["input_error"])
    if failed:
        with st.expander(f"{len(failed)} artikel gagal — lihat alasan"):
            for article in failed:
                st.text(f"{article.title} — {article.error}")
    if not valid:
        st.info("Masukkan setidaknya satu artikel dengan isi yang dapat dibaca.")
        return
    if result.get("cluster_warning"):
         st.warning(result["cluster_warning"])
    if "cluster_error" in result:
        st.error(result["cluster_error"])
        return

    groups = result["groups"]
    length, mode, _ = result["settings"]
    st.header("Hasil analisis")
    values = [
        ("Artikel diproses", str(len(valid))),
        ("Kelompok", f"{len(groups)} · {mode.lower()}"),
        ("Batas ringkasan", f"{length} kalimat"),
        ("Embedding", result["method"]),
    ]
    cells = "".join(f"<div><dt>{label}</dt><dd>{escape(value)}</dd></div>" for label, value in values)
    st.markdown(f'<dl class="nl-metrics">{cells}</dl>', unsafe_allow_html=True)
    st.caption(f"Sumber hasil ini · {result['source']} · {len(failed)} artikel gagal")
    if pending:
        st.info("Klik Proses untuk memperbarui hasil.")

    counts = result["counts"]
    labels = ["Ringkasan artikel", "Peta kelompok"]
    if not counts.empty:
        labels.append("Evaluasi topik")
    tabs = st.tabs(labels)
    with tabs[0]:
        query = st.text_input("Cari artikel", placeholder="Judul, isi, sumber, atau kata kunci kelompok").strip().casefold()
        matches = []
        for group in groups:
            selected = []
            for article_id in group.article_ids:
                article = valid[article_id]
                searchable = " ".join([article.title, article.text, article.source_name or "", *group.keywords])
                if query in searchable.casefold():
                    selected.append(article)
            matches.append((group, selected))  # selalu masuk, walau selected kosong
        total = sum(len(items) for _, items in matches)
        if query:
            st.caption(f"{total} dari {len(valid)} artikel cocok.")
        if not matches:
            st.info("Coba kata lain atau kosongkan pencarian untuk melihat semua artikel.")
        else:
            buffer = io.StringIO(newline="")
            writer = csv.writer(buffer)
            writer.writerow(["id", "judul", "ringkasan", "kelompok", "label", "sumber", "url", "penulis", "penerjemah", "lisensi", "url_lisensi"])
            for group, items in matches:
                for article in items:
                    row = [article.id, article.title, " ".join(article.summary), group.id + 1,
                           group.label, article.source_name, article.url, article.author,
                           article.translator, article.license, article.license_url]
                    writer.writerow([("'" + x if isinstance(x, str) and x.lstrip().startswith(("=", "+", "-", "@")) else x) for x in row])
            st.download_button(f"Unduh hasil CSV ({total} artikel)", buffer.getvalue().encode("utf-8-sig"),
                               "newslens-hasil.csv", "text/csv", key="export_results", on_click="ignore")
            for group_index, (group, items) in enumerate(matches):
                total_in_group = len(group.article_ids)
                if query and not items:
                    st.caption(f"{group.id + 1} · {group.label} — 0 dari {total_in_group} artikel cocok pencarian.")
                    continue
                label_count = (
                    f"{len(items)} dari {total_in_group} artikel cocok"
                    if query else f"{total_in_group} artikel"
                )
                title = f"{group.id + 1} · {group.label} ({label_count})"
                with st.expander(title, expanded=group_index == 0):
                    representative = result.get("representatives", {}).get(group.id)
                    if representative and (not query or representative in [a.title for a in items]):
                        st.caption(f"Artikel terdekat dengan pusat kelompok · {representative}")
                    
                    for index, article in enumerate(items):
                        if index:
                            st.divider()
                        show_article(article, result["source"] == SAMPLE, result.get("highlights", {}).get(article.id, []))
    with tabs[1]:
        st.caption("Setiap titik mewakili satu artikel. Arahkan penunjuk ke titik untuk membaca judulnya.")
     
        if result.get("vectors_identical"):
            st.info(
                "Banyak artikel memiliki representasi teks yang nyaris identik (artikel pendek/duplikat), "
                "sehingga titik pada peta ini saling berdekatan."
            )
        st.plotly_chart(result["figure"], use_container_width=True, config={"displaylogo": False})
        if result["score"] is not None:
            st.caption(f"Skor silhouette · {result['score']:.3f}".replace(".", ","))
    if not counts.empty:
        with tabs[2]:
            st.subheader("Topik acuan per kelompok")
            st.caption(
                f"Jumlah artikel menurut topik acuan, dari {int(counts.to_numpy().sum())} artikel berlabel. "
                "Kolom topic_actual digunakan sesudah pengelompokan."
            )
            benchmark = result.get("benchmark", [])
            if len(benchmark) == 2:
                st.subheader(f"K-means dan spherical K-means · k = {result['benchmark_k']}")
                st.caption("Kedua metode memakai artikel dan embedding yang sama. Silhouette dihitung dengan jarak Euclidean untuk keduanya.")
                for column, (name, ari, silhouette, table) in zip(st.columns(2), benchmark, strict=True):
                    with column:
                        st.markdown(f"#### {name}")
                        if ari is not None:
                            st.caption(f"ARI {ari:.3f}".replace(".", ","))
                        if silhouette is not None:
                            st.caption(f"Silhouette {silhouette:.3f}".replace(".", ","))
                        st.html(f'<div class="nl-table">{table.to_html(border=0)}</div>')
            comparison = result.get("comparison")
            if comparison and mode == "Tema tetap":
                st.markdown("#### Tema tetap")
                st.html(f'<div class="nl-table">{counts.to_html(border=0)}</div>')
                st.markdown("#### Pembanding K-means")
            if comparison:
                left, right = st.columns(2)
                for column, (name, k, score, table) in zip((left, right), comparison, strict=True):
                    with column:
                        st.markdown(f"#### {name} · {k} kelompok")
                        value = f"{score:.3f}".replace(".", ",") if score is not None else "tidak tersedia"
                        st.caption(f"Skor silhouette · {value}")
                        st.html(f'<div class="nl-table">{table.to_html(border=0)}</div>')
            else:
                st.html(f'<div class="nl-table">{counts.to_html(border=0)}</div>')
                st.caption("Perbandingan otomatis dan manual memerlukan setidaknya tiga vektor unik.")


load_dotenv()
st.set_page_config(page_title="NewsLens", page_icon="📰", layout="wide")
css = (ROOT / "assets" / "newsroom.css").read_text(encoding="utf-8-sig")
st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)
st.markdown(
    '<header class="nl-masthead"><h1>News<span>Lens</span></h1>'
    '<p>Baca ringkasan berita berbahasa Indonesia dan temukan artikel yang membahas isu serupa.</p></header>',
    unsafe_allow_html=True,
)

with st.container(key="news_workspace"):
    sources, controls = st.columns([2.5, 1], vertical_alignment="bottom")
    source = sources.radio(
        "Sumber berita", [SAMPLE, CUSTOM], horizontal=True, key="source",
        format_func=lambda option: "Koleksi berita" if option == SAMPLE else "Artikel sendiri",
    )
    with controls.popover("Pengaturan analisis", icon=":material/tune:", use_container_width=True):
        length = st.slider("Maksimum kalimat per ringkasan", 1, 3, 3, key="summary_length")
        methods = ["Tema tetap", "Otomatis", "Manual", "Spherical K-means"] if source == SAMPLE else ["Otomatis", "Manual", "Spherical K-means"]
        mode = st.radio(
            "Metode pengelompokan", methods,
            key="sample_cluster_mode" if source == SAMPLE else "cluster_mode", horizontal=True,
        )
        if mode == "Tema tetap":
            st.caption("Cocokkan isi berita dengan tema Ekonomi, Kesehatan, dan Olahraga.")
        manual_k = st.slider("Jumlah kelompok manual", 1, 8, 3, key="manual_k") if mode in {"Manual", "Spherical K-means"} else None

    use_sample = source == SAMPLE
    result = st.session_state.get("result")
    sample_data = None
    sample_error = None
    if use_sample:
        def open_input(kind: str) -> None:
            st.session_state.source = CUSTOM
            st.session_state.input_mode = kind

        url_action, csv_action = st.columns(2)
        url_action.button("Masukkan URL berita", icon=":material/link:", on_click=open_input, args=("URL",), use_container_width=True)
        csv_action.button("Unggah file CSV", icon=":material/upload_file:", on_click=open_input, args=("CSV",), use_container_width=True)
        # Keep user input widgets mounted so drafts and uploads survive a source switch.
        st.markdown("<style>[data-testid=stVerticalBlockBorderWrapper]:has(> div > .st-key-custom_inputs){display:none}</style>", unsafe_allow_html=True)
        try:
            sample_data = SAMPLE_PATH.read_bytes()
            if not isinstance(result, dict):
                show_collection_preview(sample_data)
                st.caption("Koleksi ini memuat petikan artikel dari VOA Indonesia dan Global Voices. Pilih judul untuk membaca artikel di situs sumber.")
        except (OSError, ValueError) as exc:
            sample_error = f"{SAMPLE_PATH.name} — {exc}"
            st.error(sample_error)

    with st.container(key="custom_inputs", border=True):
        input_mode = st.selectbox("Jenis masukan", ["Teks", "URL", "CSV", "Gabungan"], key="input_mode")
        active = {"Teks": "pasted", "URL": "urls", "CSV": "upload"}
        # Keep drafts and uploaded files mounted while switching the visible input.
        if input_mode != "Gabungan":
            hidden = ", ".join(f".st-key-{key}" for key in active.values() if key != active[input_mode])
            st.markdown(f"<style>{hidden} {{display:none}}</style>", unsafe_allow_html=True)
        url_draft = st.text_area("Satu URL berita per baris", key="urls")
        text_draft = st.text_area("Baris pertama sebagai judul. Pisahkan artikel dengan baris ---", key="pasted")
        csv_draft = st.file_uploader("CSV dengan kolom text", type="csv", key="upload")
        urls = url_draft if input_mode in ("URL", "Gabungan") else ""
        pasted = text_draft if input_mode in ("Teks", "Gabungan") else ""
        upload = csv_draft if input_mode in ("CSV", "Gabungan") else None
        if input_mode == "Gabungan":
            st.caption("Semua masukan yang terisi akan diproses bersama.")

    if use_sample:
        action, download = st.columns(2)
        if sample_data is not None:
            download.download_button(
                "Unduh dataset CSV", data=sample_data, file_name="berita_newslens.csv",
                mime="text/csv", icon=":material/download:", on_click="ignore", use_container_width=True,
            )
    else:
        action = st
    first_demo = use_sample and not isinstance(result, dict)
    process = action.button(
        "Coba 30 berita contoh" if first_demo else "Proses", key="demo" if first_demo else "process",
        type="primary", icon=":material/play_arrow:", disabled=bool(use_sample and sample_error),
        use_container_width=use_sample,
    )

settings = (length, mode, manual_k)
custom_input = None if use_sample else (urls, pasted, upload.file_id if upload is not None else None)
if process:
    for key in list(st.session_state):
        if key.startswith("original_"):
            del st.session_state[key]
    bar = st.progress(0, text="Membaca artikel")
    articles = [] if use_sample else ingest.parse_pasted(pasted)
    input_error = None
    try:
        if use_sample:
            articles = ingest.parse_csv(sample_data)
        elif upload is not None:
            articles.extend(ingest.parse_csv(upload.getvalue()))
    except (OSError, ValueError) as exc:
        name = SAMPLE_PATH.name if use_sample else upload.name
        input_error = f"{name} — {exc}"
    if not use_sample:
        articles.extend(ingest.fetch_url(u.strip()) for u in urls.splitlines() if u.strip())
    for idx, article in enumerate(articles, 1):
        article.id = idx
    good = [a for a in articles if a.status == "ok"]
    result = dict(articles=articles, source=source, settings=settings, input_error=input_error, custom_input=custom_input)
    if good:
        bar.progress(25, text="Meringkas artikel")
        highlights = {}
        for article in good:
            sentences = split_sentences(article.text)
            indices = textrank_indices(sentences, length)
            article.summary = [sentences[index] for index in indices]
            highlights[article.id] = indices
        bar.progress(50, text="Membentuk representasi artikel")
        model = model_resource()
        vectors, method = embed.embed_articles(good, model)
        bar.progress(75, text="Mengelompokkan berita")
        try:
            auto_k, _ = cluster.choose_k(vectors) if manual_k is None or any(a.topic_actual for a in good) else (None, {})
            if mode == "Tema tetap":
                k = None
                labels = embed.assign_themes(good, model)
            else:
                #handle error  berita tanpa  menghilangkan jejak sukses run sebelumnya
                k = manual_k if manual_k is not None else auto_k
                unique_vectors = len({tuple(row) for row in vectors})
                if k > unique_vectors:
                    result["cluster_warning"] = (
                        f"Jumlah kelompok diturunkan dari {k} ke {max(1, unique_vectors)} "
                        "karena artikel valid terlalu sedikit atau ada yang identik."
                    )
                    k = max(1, unique_vectors)
                fit = cluster.run_spherical_kmeans if mode == "Spherical K-means" else cluster.run_kmeans
                labels = fit(vectors, k)
            for article, label in zip(good, labels, strict=True):
                article.cluster_id = int(label)
            groups = cluster.label_clusters(good, labels)
            if mode == "Tema tetap":
                themes = list(embed.THEME_DESCRIPTIONS)
                for group in groups:
                    group.label = themes[group.id]
            counts = topic_counts(good, groups)
            score = cluster.score_partition(vectors, labels)
            comparison = []
            if not counts.empty and auto_k is not None and auto_k >= 3:
                for name, candidate in (("Otomatis", auto_k), ("Manual", 3)):
                    if candidate == k and mode != "Spherical K-means":
                        comparison.append((name, k, score, counts))
                    else:
                        alternative = cluster.run_kmeans(vectors, candidate)
                        alternative_groups = cluster.label_clusters(good, alternative)
                        comparison.append((name, candidate, cluster.score_partition(vectors, alternative),
                                           topic_counts(good, alternative_groups)))
            benchmark = []
            benchmark_k = manual_k or 3
            if not counts.empty and benchmark_k <= len({tuple(row) for row in vectors}):
                for name, fit in (("K-means", cluster.run_kmeans), ("Spherical K-means", cluster.run_spherical_kmeans)):
                    try:
                        predicted = fit(vectors, benchmark_k)
                    except ValueError:
                        continue
                    benchmark.append((name, topic_ari(good, predicted), cluster.score_partition(vectors, predicted),
                                      topic_counts(good, cluster.label_clusters(good, predicted))))
            result.update(
                benchmark=benchmark, benchmark_k=benchmark_k,
                groups=groups, figure=viz.scatter_figure(vectors, good, groups),
                method=method, score=score, counts=counts, comparison=comparison, highlights=highlights,
                representatives=cluster.representative_articles(vectors, good, labels),
                vectors_identical=bool(np.all(vectors == vectors[0])),
            )
        except ValueError as exc:
            result["cluster_error"] = str(exc)
    st.session_state.result = result
    bar.empty()
    if first_demo:
        # Refresh the landing controls before presenting the result and its update action.
        st.rerun()

if isinstance(result, dict):
    pending = settings != result["settings"] or source != result["source"] or custom_input != result.get("custom_input")
    with st.container(key="news_results"):
        show_results(result, pending)
