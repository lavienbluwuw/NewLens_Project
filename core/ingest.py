import csv
import io
from urllib.parse import urlsplit
from .models import Article
from .config import TIMEOUT, MIN_CHARS

def checked(article: Article) -> Article:
    if not article.text.strip():
        article.status, article.error = "error", "Isi artikel kosong."
    return article

def parse_csv(data: bytes) -> list[Article]:
    """Baca satu artikel per baris dan pertahankan kesalahan per artikel."""
    try:
        text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = data.decode("latin-1")
    reader = csv.DictReader(io.StringIO(text))
    if "text" not in (reader.fieldnames or []):
        raise ValueError("CSV harus memiliki kolom text.")
    articles = []
    for i, row in enumerate(reader, 1):
        article = Article(
            i, "csv", row.get("title") or f"Artikel {i}", row["text"] or "",
            url=row.get("url") or None,
            topic_actual=(row.get("topic_actual") or "").strip() or None,
            source_name=row.get("source") or None,
            published_date=row.get("published_at") or None,
            author=row.get("author") or None,
            translator=row.get("translator") or None,
            license=row.get("license") or None,
            license_url=row.get("license_url") or None,
        )
        articles.append(checked(article))
    return articles

def parse_pasted(text: str) -> list[Article]:
    import re
    articles = []
    for block in re.split(r"(?m)^\s*---\s*$", text):
        if block.strip():
            title, _, body = block.strip().partition("\n")
            articles.append(checked(Article(len(articles)+1, "text", title.strip(), body.strip())))
    return articles

def fetch_url(url: str) -> Article:
    """Ekstrak halaman berita publik dengan redirect yang diperiksa."""
    import ipaddress
    import socket
    from urllib.parse import urljoin
    import requests
    import trafilatura
    a = Article(0, "url", url, "", url)
    try:
        target = url
        for _ in range(6):
            dest = urlsplit(target)
            if dest.scheme not in {"https", "http"} or not dest.hostname:
                raise ValueError("URL HTTP(S) diperlukan.")
            addresses = socket.getaddrinfo(dest.hostname, dest.port or (443 if dest.scheme=="https" else 80))
            if any(not ipaddress.ip_address(x[4][0]).is_global for x in addresses):
                raise ValueError("URL harus merujuk ke situs publik.")
            with requests.get(target, timeout=TIMEOUT, allow_redirects=False) as r:
                if r.is_redirect:
                    target = urljoin(target, r.headers["Location"])
                    continue
                r.raise_for_status()
                doc = trafilatura.bare_extraction(r.content, url=target)
                if doc is None:
                    raise ValueError("Isi artikel tidak dapat diekstrak.")
                info = doc if isinstance(doc, dict) else doc.as_dict()
                a.text = info.get("text") or info.get("raw_text") or ""
                a.title = info.get("title") or url
                if len(a.text.strip()) < MIN_CHARS:
                    raise ValueError("Isi artikel kurang dari 200 karakter atau akses terbatas.")
                return a
        raise ValueError("Terlalu banyak pengalihan.")
    except Exception as exc:
        a.status, a.error = "error", str(exc)
        return a
