# NewsLens — spesifikasi Topik 4 AI5101

Transkripsi teks SPEC.md.pdf. Penanda halaman mengikuti PDF asal.

## Halaman 1
SPEC — Peringkas & Pengelompok Berita
Topik 4 · Praktikum Vibe Coding AI5101 · Ditulis sebelum coding dimulai. Dokumen ini
adalah konteks utama untuk LLM. Kalau ada konflik antara prompt dan SPEC, SPEC yang
menang kecuali prompt menyebut eksplisit bahwa SPEC diubah.
1. Tujuan
Pembaca kewalahan dengan banyaknya berita harian. Aplikasi menerima kumpulan artikel
(fokus berita berbahasa Indonesia), meringkas tiap artikel, lalu mengelompokkannya per topik
supaya isu utama terlihat dalam sekali pandang.
Pengguna: pembaca/analis berita non-teknis. Ukuran keberhasilan: 30+ artikel → kelompok
topik berlabel + ringkasan, dalam satu kali jalan.
2. Stack (dikunci)
Bagian Pilihan Alasan
UI Streamlit satu perintah 
streamlit 
run app.py
Ekstraksi URL trafilatura  + requests  (timeout 10 dtk) bagus untuk situs berita ID
Ringkasan
default
TextRank ekstraktif (implementasi sendiri: TF-IDF
kalimat + networkx.pagerank )
offline, deterministik, cepat
Ringkasan
opsional
LLM abstraktif via API (key di .env ) dinonaktifkan otomatis
jika key kosong
Representasi sentence-transformers
 paraphrase-multilingual-
MiniLM-L12-v2 ; fallback TF-IDF
model Inggris lemah untuk
teks ID
Clustering K-Means (scikit-learn ), k otomatis via silhouette
(k=3..8) atau manual
Label kelompok c-TF-IDF: 3–5 kata kunci teratas per kelompok,
stopword ID+EN dibuang
Visualisasi PCA 2D + plotly  scatter, warna = kelompok
Test pytest
Python 3.11. Semua dependensi di requirements.txt  dengan versi dipin.
## Halaman 2
3. Fitur Wajib (F) & Kriteria Penerimaan (AC)
ID Fitur Kriteria terima
F1 3 cara input URL (satu per baris): isi & judul diekstrak otomatis; URL gagal (timeout,
4xx/5xx, paywall, isi < 200 karakter) → status error  + pesan jelas, artikel lain
tetap diproses (AC4). Teks tempel: antar-artikel dipisah --- , baris pertama =
judul. CSV: kolom wajib text , opsional title , url ; UTF-8, fallback latin-1
F2 Ringkasan per
artikel
Slider 1–3 kalimat. Panjang final = 
min(slider, 3, max(1, floor(0.25 × 
jumlah_kalimat)))  (AC2). Urutan kalimat mengikuti teks asli
F3 Representasi &
clustering
Embedding atas title + text . k otomatis/manual. Minimal 3 kelompok bila
artikel ≥ 3 topik (AC3)
F4 Label otomatis Label = 3 kata kunci teratas digabung " · "
F5 Tampilan per
kelompok
Expander per kelompok: label, jumlah artikel, lalu tiap artikel: judul +
ringkasan
F6 Visualisasi 2D Scatter PCA, warna per kelompok, hover = judul
— Skala ≥ 30 artikel sekali jalan tanpa error (AC1); target < 60 dtk untuk 30 artikel di
CPU (tanpa fetch URL)
Opsional (hanya setelah F1–F6 lulus): ekspor CSV hasil · ringkasan gabungan per kelompok ·
pencarian artikel · evaluasi ROUGE.
4. Alur Pengguna
1. Pilih tab input: URL / Teks / CSV (boleh gabungan; semua digabung jadi satu daftar artikel).
2. Atur: panjang ringkasan, metode ringkasan (TextRank/LLM), k (auto/manual).
3. Klik Proses → progress bar: ambil artikel → ringkas → embed → cluster.
4. Lihat: (a) panel error untuk artikel gagal, (b) metrik ringkas (jumlah artikel OK/gagal, k,
silhouette), (c) scatter 2D, (d) daftar kelompok.
## Halaman 3
5. Struktur Data
Embedding disimpan terpisah sebagai np.ndarray  shape (n_ok, d) , urutan = artikel berstatus
ok . Koordinat PCA: np.ndarray (n_ok, 2) .
6. Struktur Repo
7. Aturan Kode (untuk LLM)
Modul core/ tidak boleh import Streamlit; fungsi murni, ber-type hint, docstring singkat.
```python
@dataclass
class Article:
    id: int
    source_type: Literal["url", "text", "csv"]
    title: str
    text: str
    url: str | None = None
    status: Literal["ok", "error"] = "ok"
    error: str | None = None
    summary: list[str] = field(default_factory=list)   # kalimat terpilih
    cluster_id: int | None = None                        # None jika error
@dataclass
class Cluster:
    id: int
    label: str
    keywords: list[str]
    article_ids: list[int]
```

```text
app.py                  # Streamlit saja: UI, state, panggil core
core/
  models.py             # Article, Cluster
  ingest.py             # fetch_url, parse_pasted, parse_csv -> list[Article]
  textutils.py          # split_sentences (regex, aman untuk singkatan ID: "dr.", 
"No.", "Rp"), stopwords
  summarize.py          # textrank_summary, llm_summary, apply_length_rule
  embed.py              # embed(texts) -> ndarray (cache model)
  cluster.py            # choose_k, run_kmeans, label_clusters
  viz.py                # pca_2d, scatter_figure
data/sample_news.csv    # cadangan demo: ≥30 artikel, ≥3 topik, sumber dicantumkan
tests/                  # satu file test per modul core
.env.example  requirements.txt  README.md  SPEC.md  PROMPT_LOG.md
```

## Halaman 4
Tidak ada exception yang lolos ke UI dari satu artikel gagal — tangkap per artikel, isi
status/error .
Konstanta (timeout, min karakter, rentang k, nama model) di satu tempat: core/config.py .
Model embedding di-cache (st.cache_resource  di app.py , bukan di core).
Tanpa rahasia di kode; baca dari .env  via python-dotenv .
Jangan tambah library di luar tabel §2 tanpa disebut di prompt.
8. Urutan Pengerjaan (1 prompt ≈ 1 langkah)
1. Skeleton repo + models.py  + config.py  + requirements.txt
2. textutils.py  + test pemecah kalimat
3. ingest.py  (CSV & teks dulu, lalu URL dengan error handling) + test
4. summarize.py  TextRank + aturan panjang + test AC2
5. embed.py  + cluster.py  + label + test (3 topik sintetis → 3 kelompok)
6. viz.py
7. app.py  integrasi end-to-end
8. data/sample_news.csv  + uji AC1–AC4 · lalu opsional
9. Rencana Uji (minimal)
AC Cara uji
AC1 Jalankan sample_news.csv  (≥30 artikel) tanpa error
AC2 Test otomatis: setiap ringkasan ≤ 3 kalimat dan mematuhi aturan 25%
AC3 Dataset 3–4 topik jelas (mis. ekonomi, olahraga, kesehatan) → ≥ 3 kelompok, label masuk akal
(cek manual)
AC4 Campur URL valid + URL rusak/404 → yang rusak tampil di panel error, sisanya diproses
10. Di Luar Lingkup
Login/akun, database, penjadwalan crawling otomatis, scraping situs ber-paywall, dukungan PDF.
11. Keputusan Terbuka (putuskan sebelum langkah terkait)
Penyedia LLM untuk ringkasan abstraktif (fitur opsional, tidak memblokir F1–F6).
Tafsir "maks 3 kalimat atau 25%": SPEC ini memakai yang lebih ketat. Konfirmasi ke asisten
jika perlu.

# Ketentuan praktikum

Sumber: Spesifikasi Tugas Praktikum Prompt Engineering.pdf.

### Halaman 1

Vibe Coding dan Prompt Engineering Deskripsi Tugas Setiap kelompok membangun satu aplikasi berbasis data atau AI dengan memanfaatkan LLM sebagai rekan pemrograman, lalu mempresentasikannya pada 3 Desember 2026. Fokus penilaian bukan hanya pada aplikasi yang jadi, tetapi juga pada cara kelompok merancang prompt, mengarahkan LLM, dan memeriksa kode yang dihasilkan. Ketentuan Kelompok dan Jadwal Tugas dikerjakan dalam kelompok berisi 3 sampai 4 orang selama 2 pertemuan praktikum atau sekitar 1 minggu kalender, dengan presentasi pada 3 Desember 2026. Ketentuan Kelompok ● Satu kelompok terdiri dari 3 sampai 4 mahasiswa. ● Setiap kelompok memilih satu topik dari daftar topik. Satu topik maksimal diambil oleh 2 kelompok, dengan sistem siapa cepat dia dapat. ● Setiap anggota memegang minimal satu peran utama berikut. Satu orang boleh merangkap jika kelompok berisi 3 orang. ○ Product owner: merumuskan kebutuhan, fitur, dan alur pengguna. ○ Prompt engineer: menyusun dan menyempurnakan prompt utama, mengelola prompt log. ○ Reviewer dan tester: membaca kode hasil LLM, menulis skenario uji, mencatat bug. ○ Integrator: merapikan repositori, menggabungkan bagian aplikasi, menyiapkan deployment atau demo. ● Kontribusi setiap anggota harus terlihat di riwayat commit dan di lembar pembagian tugas. Spesifikasi Teknis dan Aturan Vibe Coding Aplikasi wajib dikembangkan dengan bantuan LLM, dan setiap baris kode yang dikumpulkan harus bisa dijelaskan oleh anggota kelompok saat presentasi. Spesifikasi Teknis ● Bahasa utama Python. Antarmuka boleh menggunakan Streamlit, Gradio, Flask, atau FastAPI dengan frontend sederhana. ● Aplikasi harus bisa dijalankan dari repositori dengan instruksi di README, misalnya cukup dengan menginstal requirements lalu menjalankan satu perintah. ● Seluruh dependensi tercantum di requirements.txt. ● API key dan rahasia lain tidak boleh ada di repositori. Gunakan file .env dan sertakan .env.example. ● Dataset yang digunakan harus publik atau buatan sendiri, dengan sumber dicantumkan. ● Deployment online bersifat opsional dan menjadi nilai tambah, misalnya ke Streamlit Community Cloud atau Hugging Face Spaces.

### Halaman 2

Alat LLM yang Diperbolehkan Kelompok bebas memilih alat, misalnya ChatGPT, Claude, Gemini, GitHub Copilot, Cursor, Claude Code, atau model open source. Alat yang dipakai wajib disebutkan di laporan beserta untuk bagian apa alat itu digunakan. Aturan Vibe Coding 1. Mulai dari spesifikasi. Sebelum meminta kode, kelompok menulis spesifikasi singkat berisi tujuan aplikasi, fitur, alur pengguna, dan struktur data. Spesifikasi ini menjadi konteks awal bagi LLM. 2. Kerjakan bertahap. Satu prompt sebaiknya untuk satu fitur atau satu modul, bukan seluruh aplikasi sekaligus. 3. Jalankan dan uji setiap hasil. Kode dari LLM tidak langsung di-commit sebelum dijalankan dan diperiksa. 4. Catat setiap prompt penting di prompt log, termasuk prompt yang gagal. 5. Saat terjadi error, kelompok wajib mencoba memahami penyebabnya terlebih dahulu sebelum meminta LLM memperbaiki, lalu mencatat analisisnya. 6. Dilarang menyalin proyek utuh dari internet atau dari kelompok lain. Kemiripan tinggi antar kelompok akan diperiksa. Prompt Log dan Prompt Engineering Setiap kelompok wajib menyimpan prompt log berisi minimal 15 entri prompt penting dan menerapkan minimal 4 teknik prompt engineering yang berbeda. Format Prompt Log Prompt log disimpan sebagai PROMPT_LOG.md di repositori atau sebagai spreadsheet yang ditautkan di README. Setiap entri berisi kolom berikut. No Tanggal Anggota Alat LLM Tujuan Prompt Prompt Ringkasan Respons Hasil Tindak Lanjut 1 27 Nov Andi Claude Membuat struktur awal aplikasi Streamlit Teks prompt lengkap Membuat 3 file dan requireme nts Berhasil sebagian , ada import yang salah Diperbai ki manual, lihat entri 2 Kolom Hasil diisi dengan berhasil, berhasil sebagian, atau gagal. Prompt yang gagal tetap dicatat karena menjadi bahan refleksi. Teknik Prompt Engineering Kelompok memilih minimal 4 teknik dari daftar berikut, lalu memberi contoh nyata

### Halaman 3

penggunaannya di laporan beserta perbandingan hasil sebelum dan sesudah teknik diterapkan. ● Role prompting, memberi peran pada LLM, misalnya sebagai senior Python developer. ● Context setting, menyertakan spesifikasi, struktur folder, atau potongan kode yang relevan. ● Few shot prompting, memberi contoh input dan output yang diharapkan. ● Constraint prompting, menetapkan batasan seperti versi library, gaya kode, atau larangan library tertentu. ● Chain of thought atau langkah demi langkah: meminta LLM merencanakan sebelum menulis kode. ● Output formatting, meminta format jawaban tertentu, misalnya hanya kode atau diff. ● Iterative refinement, memperbaiki prompt berdasarkan respons sebelumnya. ● Self review, meminta LLM meninjau kode sendiri untuk mencari bug atau celah keamanan. Deliverables dan Pengumpulan Semua deliverables dikumpulkan paling lambat 2 Desember 2026 pukul 23.59 WIB melalui satu tautan repositori GitHub per kelompok. No Deliverable Format Isi Minimum 1 Repositori aplikasi GitHub, publik atau akses diberikan ke asisten Kode sumber, requirements, .env.example, README 2 README README.md Deskripsi aplikasi, anggota dan peran, cara instalasi dan menjalankan, tangkapan layar, tautan deployment jika ada 3 Spesifikasi awal SPEC.md Tujuan, fitur, alur pengguna, struktur data, ditulis sebelum coding dimulai 4 Prompt log PROMPT_LOG.md atau spreadsheet Minimal 15 entri dengan format yang ditentukan 5 Slide presentasi PDF atau tautan Maksimal 12 slide Penamaan repositori: praktikum-vibecoding-kelompok-XX, dengan XX nomor kelompok. Commit setelah batas waktu tidak dinilai.

### Halaman 4

Presentasi Presentasi dilaksanakan pada 3 Desember 2026 dengan durasi 15 menit per kelompok Susunan Paparan 1. Masalah yang diselesaikan dan gambaran aplikasi. 2. Arsitektur dan alur aplikasi. 3. Demo langsung fitur wajib. 4. Contoh prompt terbaik dan prompt yang gagal, beserta pelajarannya. 5. Bagian kode yang dimodifikasi manual dan alasannya. Rubrik Penilaian Nilai akhir terdiri dari 80% nilai kelompok dan 20% nilai individu. Nilai Kelompok Komponen Bobot Kriteria Nilai Tinggi Fungsionalitas aplikasi 30% Semua fitur wajib berjalan, aplikasi stabil saat demo, mudah dijalankan dari README Kualitas prompt engineering 25% Minimal 4 teknik diterapkan dengan contoh nyata, ada perbandingan sebelum dan sesudah, prompt log lengkap dan jujur Pemahaman dan kualitas kode 25% Kode rapi, modifikasi manual bermakna, tidak ada rahasia di repositori, ada pengujian Presentasi 20% Tepat waktu, demo jelas, mampu menjawab pertanyaan Nilai Individu Nilai individu ditentukan dari kemampuan menjelaskan kode saat tanya jawab, kontribusi di riwayat commit dan prompt log, serta penilaian sejawat oleh sesama anggota kelompok. Pengurangan Nilai ● Terlambat mengumpulkan: pengurangan 10 poin per hari.
