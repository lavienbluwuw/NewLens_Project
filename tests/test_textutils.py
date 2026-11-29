from core.textutils import split_sentences

def test_abbreviations():
    assert split_sentences("dr. Ali datang. Harga Rp 5.000. Aman? Ya!") == ["dr. Ali datang.", "Harga Rp 5.000.", "Aman?", "Ya!"]
