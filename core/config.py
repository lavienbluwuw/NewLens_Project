TIMEOUT = 10
MIN_CHARS = 200
MODEL = "paraphrase-multilingual-MiniLM-L12-v2"
K_RANGE = range(3, 9)
SEED = 42

# Header browser umum: sebagian situs berita menolak User-Agent bawaan python-requests (HTTP 403).
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                  "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept-Language": "id-ID,id;q=0.9,en;q=0.8",
}

ALLOWED_NEWS_HOSTS = {
    "kompas.com", "detik.com", "tempo.co", "antaranews.com",
    "voaindonesia.com", "bbc.com", "cnnindonesia.com",
}  # longgarkan/pindah ke env var sesuai kebutuhan

