from core.textutils import split_sentences

def test_abbreviations():
    assert split_sentences("dr. Ali datang. Harga Rp 5.000. Aman? Ya!") == ["dr. Ali datang.", "Harga Rp 5.000.", "Aman?", "Ya!"]


def test_indonesian_abbreviations_not_split():
    cases = {
        "Rapat di Jl. Sudirman berjalan lancar. Semua hadir.": ["Rapat di Jl. Sudirman berjalan lancar.", "Semua hadir."],
        "Kuasa hukum Budi Santoso, S.H. menolak tuduhan itu. Sidang ditunda.": ["Kuasa hukum Budi Santoso, S.H. menolak tuduhan itu.", "Sidang ditunda."],
        "Dosen M. Yusuf, M.Si. memberi materi. Mahasiswa mencatat.": ["Dosen M. Yusuf, M.Si. memberi materi.", "Mahasiswa mencatat."],
        "Data tsb. sudah diperbarui. Laporan dirilis.": ["Data tsb. sudah diperbarui.", "Laporan dirilis."],
    }
    for text, expected in cases.items():
        assert split_sentences(text) == expected

def test_list_abbreviation_can_end_sentence():
    assert split_sentences("Ia membeli beras, gula, dll. Harga naik.") == ["Ia membeli beras, gula, dll.", "Harga naik."]
    