# 24 prompt Claude Code untuk NewsLens

Salin satu blok prompt per tahap. Teknik di bawah adalah rancangan. Catat teknik yang benar-benar digunakan di PROMPT_LOG.md. Prompt 01–18 diambil dari rancangan lengkap yang tersedia, dengan penyesuaian pada 01, 02, dan 09. Prompt 19 dilengkapi dari bagian yang terbaca. Prompt 20–24 disusun ulang dari roadmap dan konteks yang tersedia.

PE01 Role prompting · PE02 Context setting · PE03 Few-shot · PE04 Constraint prompting · PE05 Step-by-step planning · PE06 Output formatting · PE07 Iterative refinement · PE08 Self-review.

## Prompt 01 — Requirement analysis

PE01 · PE02 · PE05

```text
Bertindaklah sebagai Senior Software Architect dan NLP Engineer.

Baca SPEC.md secara menyeluruh. Analisis kebutuhan aplikasi NewsLens untuk Topik 4 Praktikum AI5101.

Identifikasi:
- Functional requirements F1–F6.
- Acceptance criteria AC1–AC4.
- Input, process, dan output.
- Dependensi antar-modul.
- Teknologi dan algoritma.
- Potensi risiko implementasi.
- Kondisi edge case.

Buat rencana implementasi bertahap sesuai urutan SPEC.md.

Jangan menulis kode atau mengubah file pada tahap ini. Jelaskan hasil analisis dalam bahasa Indonesia.

Periksa status sumber di SPEC.md. Jika kedua PDF sudah tersedia, cocokkan F1–F6, AC1–AC4, kontrak data dan rubrik langsung dengan halaman sumber. Laporkan perbedaan dan butir yang belum terverifikasi. Ajukan koreksi SPEC.md untuk persetujuan sebelum masuk Prompt 02.
```

## Prompt 02 — Project skeleton

PE02 · PE04

```text
Berdasarkan SPEC.md dan CLAUDE.md, buat skeleton repository NewsLens.

Buat struktur folder core/, data/, dan tests/. Buat app.py, README.md, requirements.txt, dan modul yang tercantum dalam SPEC.md. Pertahankan PROMPT_LOG.md, .gitignore, dan .env.example dari paket ini. Gabungkan perubahan yang diperlukan tanpa menimpa catatan aktual.

Untuk modul yang belum dikerjakan, gunakan placeholder yang jelas.

Gunakan Python 3.11. Tentukan dependensi dengan versi yang kompatibel dan dipin. Jelaskan jika kompatibilitasnya belum dapat diverifikasi.

Pastikan .env, .venv, cache, dan file rahasia tidak masuk Git.

Jangan mengimplementasikan algoritma NLP atau GUI terlebih dahulu.

Tampilkan struktur folder akhir, fungsi masing-masing file, dan cara memverifikasi project setup.
```

## Prompt 03 — Data model dan configuration

PE02 · PE04 · PE06

```text
Implementasikan core/models.py dan core/config.py sesuai SPEC.md.

Gunakan Python dataclass untuk Article dan Cluster. Pertahankan seluruh atribut, tipe data, dan default value sesuai spesifikasi.

Pada config.py, pusatkan konfigurasi timeout URL, minimum panjang artikel URL, nama model embedding, rentang k, batas panjang ringkasan, dan random state.

Tambahkan unit test untuk memverifikasi inisialisasi dataclass dan default value.

Jangan mengimpor Streamlit pada modul core.

Jalankan pengujian yang relevan.

Jelaskan hubungan Article, Cluster, embedding matrix, dan koordinat PCA dalam pipeline aplikasi.
```

## Prompt 04 — Dataset preparation dan EDA

PE02 · PE03 · PE04

```text
Bertindaklah sebagai Data Engineer.

Siapkan dataset pengujian NewsLens pada data/sample_news.csv dengan minimal 30 artikel berbahasa Indonesia.

Gunakan tiga kategori:
- Ekonomi: 10 artikel.
- Kesehatan: 10 artikel.
- Olahraga: 10 artikel.

Gunakan artikel sintetis buatan sendiri dengan variasi kosakata, panjang teks, dan subtopik. Tandai sumber sebagai synthetic dan jangan mengarang URL publik.

Gunakan kolom id, title, text, url, source, dan topic_actual.

Kolom topic_actual hanya digunakan untuk evaluasi dan tidak boleh menjadi input clustering.

Lakukan EDA berupa jumlah artikel, missing value, duplikasi, distribusi topik, jumlah kata, dan jumlah kalimat.

Laporkan hasil EDA aktual setelah dataset dibuat.
```

## Prompt 05 — Sentence splitting — baseline

PE02 · Baseline prompt

```text
Buat fungsi split_sentences(text) pada core/textutils.py untuk memisahkan artikel berbahasa Indonesia menjadi daftar kalimat.

Ikuti SPEC.md. Buat implementasi sederhana dan jalankan beberapa contoh pengujian.

Laporkan hasil aktual, termasuk jika terdapat kalimat yang gagal dipisahkan dengan benar.
```

## Prompt 06 — Sentence splitting — few-shot refinement

PE03 · PE04 · PE07

```text
Review implementasi split_sentences() sebelumnya berdasarkan hasil pengujian aktual.

Perbaiki fungsi agar dapat menangani singkatan bahasa Indonesia, tanda tanya, tanda seru, angka desimal, dan input kosong.

Gunakan contoh berikut:

Input:
"dr. Andi memeriksa pasien. Pasien sudah membaik."

Expected output:
["dr. Andi memeriksa pasien.", "Pasien sudah membaik."]

Input:
"Harga mencapai Rp 5.000. Pemerintah melakukan evaluasi."

Expected output:
["Harga mencapai Rp 5.000.", "Pemerintah melakukan evaluasi."]

Input:
"Apakah inflasi turun? Pemerintah sedang mengevaluasi."

Expected output:
["Apakah inflasi turun?", "Pemerintah sedang mengevaluasi."]

Input:
""

Expected output:
[]

Pertahankan teks asli dan gunakan regex tanpa library NLP tambahan.

Tambahkan unit test untuk seluruh contoh. Jalankan pengujian dan bandingkan hasil sebelum dan sesudah refinement.
```

## Prompt 07 — CSV ingestion

PE02 · PE03 · PE04

```text
Implementasikan fungsi parse_csv() pada core/ingest.py sesuai SPEC.md.

Fungsi menerima data CSV dan menghasilkan list[Article].

Ketentuan:
- Kolom text wajib.
- Kolom title dan url opsional.
- Gunakan UTF-8 dengan fallback Latin-1.
- Tangani CSV kosong, kolom wajib yang hilang, dan artikel kosong dengan pesan yang jelas.
- Jangan menggunakan topic_actual sebagai fitur pemrosesan.
- Artikel tidak valid tidak boleh menghentikan pemrosesan artikel valid.

Gunakan dataset sample_news.csv sebagai salah satu data pengujian.

Tambahkan unit test untuk CSV valid, CSV kosong, missing column, dan encoding Latin-1.

Jangan mengimplementasikan input URL atau Streamlit pada tahap ini.
```

## Prompt 08 — Manual text ingestion

PE03 · PE04

```text
Implementasikan parse_pasted() pada core/ingest.py.

Gunakan format input berikut:

Perkembangan Ekonomi Indonesia
Pertumbuhan ekonomi menunjukkan perkembangan positif. Pemerintah melakukan evaluasi kebijakan.
---
Pertandingan Sepak Bola
Tim nasional berhasil memenangkan pertandingan. Pelatih memberikan apresiasi.

Expected output:
Dua objek Article dengan source_type="text". Baris pertama masing-masing bagian menjadi title, dan baris berikutnya menjadi text.

Gunakan separator --- antarartikel.

Tangani whitespace, input kosong, separator berulang, dan artikel tanpa isi.

Pertahankan teks asli dan gunakan struktur Article dari models.py.

Tambahkan unit test dan jalankan pengujian aktual.
```

## Prompt 09 — URL extraction dan error handling

PE01 · PE04 · PE08

```text
Bertindaklah sebagai Python Data Engineer.

Implementasikan fetch_url() pada core/ingest.py menggunakan requests dan trafilatura sesuai SPEC.md.

Ekstrak judul dan isi artikel dari URL.

Ketentuan:
- Timeout 10 detik.
- Tangani HTTP 4xx dan 5xx.
- Tangani timeout dan connection error.
- Tangani URL tidak valid.
- Tangani kegagalan ekstraksi dan paywall tanpa mencoba melewati pembatasan akses.
- Artikel URL dengan isi kurang dari 200 karakter harus ditandai error.
- Simpan pesan kesalahan pada Article.error.
- Kegagalan satu URL tidak boleh menghentikan artikel lain.

Gunakan konfigurasi dari core/config.py.

Buat unit test dengan mocking respons HTTP agar pengujian tidak bergantung pada koneksi internet.

Lakukan self-review terhadap error handling dan laporkan keterbatasannya.

Untuk URL masukan pengguna, cegah akses ke jaringan internal dan alamat loopback, termasuk melalui redirect. Uji penolakan dengan mock.
```

## Prompt 10 — Perancangan algoritma TextRank

PE01 · PE05 · PE06

```text
Bertindaklah sebagai NLP Lecturer dan Machine Learning Engineer.

Rancang algoritma TextRank ekstraktif sesuai SPEC.md menggunakan:

1. Sentence splitting.
2. TF-IDF per kalimat.
3. Cosine similarity.
4. Sentence similarity graph.
5. NetworkX PageRank.
6. Sentence ranking.
7. Sentence selection.
8. Penyusunan kalimat berdasarkan urutan asli.

Jelaskan rumus, dimensi matriks, input, proses, dan output setiap tahap.

Gunakan satu contoh artikel sederhana untuk menjelaskan bagaimana skor kepentingan kalimat diperoleh.

Tampilkan pseudocode dan rencana unit test.

Jangan mengimplementasikan kode final sebelum rancangan diperiksa.
```

## Prompt 11 — Implementasi TextRank

PE02 · PE04

```text
Implementasikan core/summarize.py berdasarkan rancangan TextRank sebelumnya dan SPEC.md.

Buat fungsi textrank_summary() serta apply_length_rule().

Gunakan TF-IDF, cosine similarity, dan networkx.pagerank.

Aturan panjang ringkasan:

L = min(slider, 3, max(1, floor(0.25 * jumlah_kalimat)))

Jika artikel kosong, kembalikan ringkasan kosong.

Hilangkan self-similarity pada graph. Tangani artikel pendek, kalimat identik, vocabulary kosong, dan graph tanpa edge secara deterministik.

Kalimat terpilih harus berasal dari artikel asli dan dikembalikan sesuai urutan aslinya.

Gunakan type hints dan docstring.

Jangan menggunakan API LLM untuk TextRank.

Tambahkan unit test dan jelaskan setiap tahapan algoritma.
```

## Prompt 12 — Pengujian TextRank dan AC2

PE03 · PE08

```text
Bertindaklah sebagai Software Quality Assurance Engineer.

Review dan uji implementasi TextRank pada core/summarize.py.

Gunakan kasus berikut untuk apply_length_rule dengan slider=3:

- 0 kalimat: expected 0.
- 1 kalimat: expected 1.
- 4 kalimat: expected 1.
- 8 kalimat: expected 2.
- 12 kalimat: expected 3.
- 20 kalimat: expected 3.

Uji juga slider=1 dan slider=2.

Pastikan setiap kalimat ringkasan berasal dari teks asli, urutan kalimat dipertahankan, dan aturan panjang SPEC.md terpenuhi.

Tambahkan test parametrized menggunakan pytest.

Jalankan test_summarize.py dan laporkan hasil aktual. Jika ada kegagalan, jelaskan penyebabnya sebelum mengusulkan perubahan kode.
```

## Prompt 13 — Text embedding dengan MiniLM

PE01 · PE02 · PE04

```text
Bertindaklah sebagai Machine Learning Engineer.

Implementasikan core/embed.py menggunakan SentenceTransformer dengan model paraphrase-multilingual-MiniLM-L12-v2.

Representasi setiap artikel harus berasal dari gabungan title dan original text, bukan ringkasan atau label kategori.

Kembalikan embedding sebagai numpy.ndarray dengan shape (n_articles, embedding_dimension).

Sediakan fallback TF-IDF ketika model tidak dapat dimuat. Gunakan satu representasi yang konsisten untuk seluruh batch.

Modul core tidak boleh mengimpor Streamlit. Desain fungsi agar model dapat di-cache dari app.py.

Tangani input kosong dan kegagalan model.

Jelaskan batas panjang input model dan potensi truncation artikel. Jangan mengubah strategi representasi SPEC.md tanpa persetujuan.

Tambahkan unit test dengan mock model dan pengujian fallback. Laporkan dimensi embedding serta hasil pengujian aktual.
```

## Prompt 14 — K-Means clustering

PE01 · PE04

```text
Implementasikan fungsi run_kmeans() pada core/cluster.py menggunakan scikit-learn.

Input berupa matriks embedding numerik dan jumlah cluster k.

Output berupa label cluster untuk setiap artikel.

Gunakan random state yang konsisten dari config.py.

Validasi dimensi matriks, jumlah sampel, nilai k, dan kondisi embedding identik.

Jangan menggunakan topic_actual sebagai input model.

Jalankan clustering pada embedding asli, bukan hasil PCA.

Jelaskan fungsi objektif K-Means, centroid, assignment, update centroid, dan convergence.

Tambahkan unit test menggunakan tiga kelompok data sintetis yang terpisah dengan jelas.
```

## Prompt 15 — Automatic cluster selection

PE04 · PE05 · PE08

```text
Implementasikan choose_k() pada core/cluster.py.

Gunakan Silhouette Score untuk memilih jumlah cluster terbaik dari rentang k=3 sampai k=8 sesuai SPEC.md.

Hanya evaluasi nilai k yang valid berdasarkan jumlah sampel dan jumlah kelompok unik yang dihasilkan.

Silhouette Score hanya dihitung jika terdapat minimal dua label cluster dan jumlah label kurang dari jumlah sampel.

Tangani kasus jumlah artikel terlalu sedikit, embedding identik, atau tidak adanya kandidat k yang valid dengan pesan yang jelas.

Pertahankan opsi manual k.

Laporkan nilai silhouette setiap kandidat yang benar-benar dievaluasi dan nilai k terpilih.

Tambahkan unit test dan lakukan self-review terhadap edge case.
```

## Prompt 16 — Automatic topic labeling dengan c-TF-IDF

PE02 · PE03 · PE04

```text
Implementasikan fungsi label_clusters() pada core/cluster.py menggunakan pendekatan class-based TF-IDF.

Gabungkan dokumen berdasarkan cluster_id sebagai class document.

Hitung bobot kata dengan c-TF-IDF, buang stopword bahasa Indonesia dan Inggris, kemudian pilih tiga kata dengan bobot tertinggi sebagai label kelompok.

Format label:

"Ekonomi · Inflasi · Pasar"

Label tersebut hanya contoh format. Jangan melakukan hardcoding kategori atau kata kunci.

Kembalikan objek Cluster yang berisi id, label, keywords, dan article_ids.

Tangani vocabulary kosong dan cluster yang memiliki kurang dari tiga kata valid.

Jelaskan perbedaan TF-IDF biasa dengan c-TF-IDF, termasuk rumus yang diimplementasikan.

Tambahkan unit test dan periksa hasil label pada dataset sintetis.
```

## Prompt 17 — Evaluasi pipeline NLP dan clustering

PE08 · PE07

```text
Lakukan review pipeline summarize.py, embed.py, dan cluster.py.

Jalankan pipeline terhadap data/sample_news.csv.

Laporkan:
- Jumlah artikel valid.
- Jumlah ringkasan.
- Dimensi embedding aktual.
- Metode embedding yang benar-benar digunakan.
- Jumlah cluster terpilih.
- Silhouette Score aktual.
- Jumlah anggota setiap cluster.
- Kata kunci setiap cluster.
- Waktu pemrosesan.

Jika topic_actual tersedia, gunakan hanya untuk evaluasi eksternal, misalnya Adjusted Rand Index.

Periksa bahwa setiap artikel terhubung dengan embedding dan cluster_id yang benar.

Analisis kelemahan hasil clustering tanpa mengarang metrik atau memaksakan kategori.

Jangan mengubah kode sampai penyebab masalah dijelaskan.
```

## Prompt 18 — PCA dan Plotly visualization

PE02 · PE04 · PE06

```text
Implementasikan core/viz.py sesuai SPEC.md.

Buat fungsi pca_2d() yang menerima embedding matrix dengan shape (n,d) dan menghasilkan koordinat dengan shape (n,2).

Buat fungsi scatter_figure() menggunakan Plotly.

Ketentuan visualisasi:
- Satu titik mewakili satu artikel.
- Warna berdasarkan cluster_id.
- Legend menampilkan label topik.
- Hover menampilkan judul artikel.
- Sumbu X adalah Principal Component 1.
- Sumbu Y adalah Principal Component 2.

PCA hanya digunakan untuk visualisasi, bukan input clustering.

Tangani input kosong, satu artikel, dan dimensi embedding yang tidak mencukupi.

Tambahkan unit test untuk bentuk matriks output serta konsistensi jumlah titik.

Jangan mengimpor Streamlit pada viz.py.
```

## Prompt 19 — UI/UX design Streamlit

PE01 · PE02 · PE06

```text
Bertindaklah sebagai Senior UI/UX Designer dan Streamlit Developer. Rancang dashboard satu halaman untuk seluruh fitur wajib SPEC.md. Buat wireframe teks yang mencakup sidebar konfigurasi, tab URL/Teks/CSV, tombol Proses, progres, kesalahan per artikel, ringkasan, kelompok bertopik, dan scatter plot. Tentukan perilaku pada input kosong, semua artikel gagal, dan jumlah artikel terlalu kecil untuk clustering. Petakan komponen ke fungsi core dan jelaskan state sesi serta cache model. Sajikan alur interaksi dan tabel komponen. Tunda implementasi hingga rancangan disetujui.
```

## Prompt 20 — Implementasi GUI Streamlit

PE02 · PE04 · PE06

```text
Implementasikan kerangka app.py berdasarkan rancangan yang disetujui pada Prompt 19. Sediakan tab URL/Teks/CSV, slider ringkasan 1–3, pilihan k otomatis/manual, dan area progres, pesan kesalahan, serta hasil. Validasi input dan gunakan label berbahasa Indonesia. Siapkan state per sesi dan batas pemicu proses. Gunakan komponen Streamlit tanpa menambahkan fitur opsional. Jalankan pemeriksaan syntax dan smoke test bila lingkungan mendukung. Laporkan perilaku yang benar-benar diamati.
```

## Prompt 21 — Integrasi pipeline end-to-end

PE02 · PE04 · PE05

```text
Hubungkan GUI dengan ingestion, TextRank, embedding, K-Means, c-TF-IDF, PCA, dan Plotly sesuai SPEC.md. Jaga urutan artikel valid dengan baris embedding, cluster_id dan titik grafik. Teruskan artikel valid ketika sebagian input gagal dan tampilkan pesan per artikel. Tampilkan fallback embedding dan kondisi clustering tidak tersedia secara jelas. Simpan hasil per sesi dan cache pemuatan model agar perubahan widget biasa tidak memicu analisis ulang. Uji tiga jalur input dan kasus campuran dengan URL yang dimock. Laporkan perintah dan hasil aktual.
```

## Prompt 22 — Debugging dan iterative refinement

PE07 · PE08

```text
Periksa hasil integrasi aktual dan pilih satu masalah dengan dampak tertinggi. Catat input minimal serta perilaku yang diharapkan dan teramati. Reproduksi dengan tes atau langkah manual, jelaskan akar masalah, terapkan perubahan minimal, lalu jalankan kembali pemeriksaan terkait. Bandingkan bukti sebelum dan sesudah. Jika tidak ada masalah yang dapat direproduksi, laporkan cakupan pemeriksaan dan pertahankan kode.
```

## Prompt 23 — Acceptance testing AC1–AC4

PE05 · PE06 · PE08

```text
Gunakan pemetaan AC1–AC4 yang telah dicocokkan dengan PDF. Jalankan pytest dan uji alur aplikasi dengan dataset minimal 30 artikel dari sedikitnya tiga topik berbeda. Ukur waktu CPU tanpa fetch URL sesuai target yang dikonfirmasi dan sebutkan kondisi cache. Verifikasi panjang, asal dan urutan kalimat ringkasan, jumlah dan kewajaran cluster, serta pemrosesan artikel valid ketika satu URL gagal. Rekam metode embedding, jumlah artikel valid, k, silhouette bila tersedia, dan bukti tiap kriteria. Buat tabel uji berisi input, expected, observed, status, dan referensi bukti. Tandai pemeriksaan yang belum dijalankan atau masih terblokir.
```

## Prompt 24 — Review repository dan kesiapan pengumpulan

PE02 · PE06 · PE08

```text
Audit repositori terhadap SPEC.md, TASKS.md, dan ketentuan pengumpulan yang telah diverifikasi. Periksa README.md, identitas dan kontribusi anggota, setup dan cara menjalankan aplikasi, dataset beserta asalnya, dependensi, tes, screenshot aktual bila tersedia, dan ketiadaan rahasia. Hitung entri prompt aktual dan teknik yang benar-benar digunakan. Periksa apakah percobaan berhasil serta gagal terdokumentasi sesuai rubrik. Siapkan outline presentasi dari bukti aktual dan daftar kekurangan pengumpulan. Jangan mengarang bukti, mengisi data anggota, commit, atau push tanpa persetujuan.
```

## Prompt 25 — Code review & audit celah edge-case

PE01 · PE02 · PE04 · PE06 · PE08

```text
Bertindaklah sebagai Senior Python QA Engineer dan Security Reviewer. Saya berperan sebagai Reviewer & Tester untuk aplikasi Streamlit "NewsLens" (Peringkas dan Pengelompok Berita Bahasa Indonesia).

Lakukan code review kritis terhadap arsitektur dan potongan kode repositori berikut di file pdf kode pyton ai (terutama `app.py`, `core/ingest.py`, `core/cluster.py`, dan `core/summarize.py`) berdasarkan spesifikasi tugas di file pdf spek vibe coding

Fokus audit pada:
- Bug di `app.py` saat jumlah artikel valid < `k` (misal 2 dari 3 URL gagal diambil saat mode Manual `k=3`): apakah ringkasan artikel valid ikut tertahan oleh `cluster_error`?
- Kerentanan scraping di `core/ingest.py` (`fetch_url`): apakah absennya header `User-Agent` berisiko memicu HTTP 403 dari portal berita Indonesia?
- Edge-case input: artikel kembar/duplikat yang membuat vektor unik < `k`, serta artikel sangat pendek (1–2 kalimat).

Format Output:
- Tabel Temuan Bug (Kolom: File & Fungsi, Tingkat Keparahan, Deskripsi Bug, Dampak saat Demo).
- Jangan tulis ulang seluruh file; berikan hanya potongan kode perbaikan minimal (diff) untuk bagian yang kritis.
```

## Prompt 26 — Audit khusus Fitur 5 (tampilan kelompok) & Fitur 6 (visualisasi PCA 2D)

PE02 · PE06 · PE07 · PE08

```text
beri audit khusus utk fitur 5 dan 6
```
