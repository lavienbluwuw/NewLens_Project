from core.summarize import apply_length_rule, textrank_summary

def test_lengths():
    assert [apply_length_rule(i,3) for i in [0,1,4,8,12,20]] == [0,1,1,2,3,3]

def test_summary():
    text = "Harga beras naik. Petani memanen beras. Pasar menyediakan beras. Hujan turun."
    result = textrank_summary(text,3)
    assert len(result)==1 and result[0] in text
