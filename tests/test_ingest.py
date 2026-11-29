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
