from core.embed import embed

def test_fallback():
    x, method = embed(["harga beras", "pasar beras"], None)
    assert x.shape[0]==2 and method=="TF-IDF"
