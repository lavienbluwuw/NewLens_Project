from core.ingest import parse_pasted, parse_csv, fetch_url

def test_invalid_row_isolated():
    articles = parse_csv("title,text\nJudul,café\nKosong,".encode("latin-1"))
    assert articles[0].text == "café" and articles[1].status == "error"

def test_paste():
    assert len(parse_pasted("A\nIsi.\n---\nB\nIsi lain.")) == 2

def test_mixed_url(monkeypatch):
    import requests, socket, trafilatura
    class Response:
        is_redirect = False
        content = b"article"
        def __enter__(self): return self
        def __exit__(self, *args): pass
        def raise_for_status(self): pass
    def get(url, **kwargs):
        if url.endswith("missing"):
            raise requests.HTTPError("404")
        return Response()
    monkeypatch.setattr(socket,"getaddrinfo",lambda *args: [(0,0,0,"",("93.184.216.34",80))])
    monkeypatch.setattr(requests,"get",get)
    monkeypatch.setattr(trafilatura,"bare_extraction",lambda *a,**kw: {"title":"Berita","text":"Artikel berita. "*20})
    bad, ok = [fetch_url("https://example.com/"+path) for path in ["missing","ok"]]
    assert bad.status=="error" and "404" in bad.error and ok.status=="ok"

def test_csv_semicolon_and_tab():
    for sep in [";", "\t"]:
        articles = parse_csv(f"title{sep}text\nJudul{sep}Isi, dengan koma.".encode())
        assert articles[0].title == "Judul" and articles[0].text == "Isi, dengan koma."

def test_csv_without_text_column():
    import pytest
    with pytest.raises(ValueError, match="kolom text"):
        parse_csv(b"title,isi\nA,B")

def test_url_sends_headers_and_explains_403(monkeypatch):
    import requests, socket
    sent = {}
    class Forbidden:
        status_code = 403
    def get(url, **kwargs):
        sent.update(kwargs.get("headers") or {})
        raise requests.HTTPError("403 Client Error", response=Forbidden())
    monkeypatch.setattr(socket, "getaddrinfo", lambda *args: [(0,0,0,"",("93.184.216.34",80))])
    monkeypatch.setattr(requests, "get", get)
    article = fetch_url("https://example.com/berita")
    assert "Mozilla" in sent["User-Agent"]
    assert article.status == "error" and "HTTP 403" in article.error and "Tempel" in article.error

def test_csv_header_only_or_empty():
    import pytest
    with pytest.raises(ValueError, match="CSV tidak berisi artikel."):
        parse_csv(b"title,text\n")
    with pytest.raises(ValueError, match="CSV kosong."):
        parse_csv(b"  \n")

def test_csv_column_names_case_insensitive():
    articles = parse_csv(b"Title;TEXT\nA;Isi.")
    assert len(articles) == 1 and articles[0].title == "A" and articles[0].text == "Isi."

def test_csv_duplicate_text_marked():
    articles = parse_csv(b"title,text\nA,Isi sama.\nB,Isi  sama.\nC,Isi lain.")
    assert [a.status for a in articles] == ["ok", "error", "ok"]
    assert articles[1].error == "Duplikat artikel 1."

def test_csv_empty_rows_not_duplicates():
    articles = parse_csv(b"title,text\nA,\nB,")
    assert all(a.error == "Isi artikel kosong." for a in articles)