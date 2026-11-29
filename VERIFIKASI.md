# Verifikasi NewsLens

## Koleksi berita asli, 28 November 2026

Demo Streamlit dijalankan dengan MiniLM dari cache, TextRank maksimal tiga kalimat dan K-Means otomatis. 4 kelompok terbentuk dalam mode otomatis dari 30 artikel. Skor silhouette sebesar 0,088. Jumlah artikel gagal: 0.

| Kelompok dan kata kunci | Ekonomi | Kesehatan | Olahraga |
| --- | ---: | ---: | ---: |
| 1 · silat · indonesia · pencak | 0 | 0 | 8 |
| 2 · bolivia · pertandingan · es | 0 | 0 | 1 |
| 3 · kesehatan · imunisasi · tidak | 3 | 10 | 1 |
| 4 · persen · ekonomi · pertumbuhan | 7 | 0 | 0 |
| **Jumlah** | **10** | **10** | **10** |

Kelompok 3 mencakup 3 ekonomi, 10 kesehatan, 1 olahraga. Salah satu anggotanya adalah “Tiada Waktu Tambahan bagi Pejabat FIFA Asal Karibia dari Dakwaan Departemen Kehakiman AS” dengan topik acuan olahraga. Topik acuan hanya digunakan untuk menghitung tabel setelah pengelompokan.

## Riwayat demo sintetis, 26 November 2026

Seluruh 14 tes lulus dengan Python 3.11 di lingkungan virtual proyek melalui `python -m pytest -q`. Dua tes antarmuka Streamlit menggunakan jalur TF-IDF. Tes tersebut memeriksa tombol demo, pembukaan teks asli, perubahan slider dan pemrosesan ulang, jumlah per topik, serta detail artikel gagal sesudah rerun.

Pengujian antarmuka terpisah memakai MiniLM dari cache lokal. Tombol demo memproses 30 artikel dengan batas tiga kalimat dan mode otomatis. K-Means memilih empat kelompok dengan silhouette 0,159139. Perubahan ke mode manual menampilkan pesan pembaruan dan menghasilkan tiga kelompok setelah tombol Proses ditekan.

| Kelompok dan kata kunci | Ekonomi | Kesehatan | Olahraga |
| --- | ---: | ---: | ---: |
| 1 · pemeriksaan · perawat · petugas | 0 | 10 | 0 |
| 2 · pelatih · pemain · latihan | 0 | 0 | 9 |
| 3 · harga · pasar · koperasi | 10 | 0 | 0 |
| 4 · tanjakan · balap · kecepatan | 0 | 0 | 1 |
| **Jumlah** | **10** | **10** | **10** |

Embedding dan penamaan kelompok memakai judul serta isi artikel. Evaluasi mencocokkan anggota kelompok dengan kolom `topic_actual` setelah model selesai. Kelompok keempat hanya berisi “Pesepeda mencoba rute tanjakan”. Sampel ini memperlihatkan bahwa satu topik acuan bisa tersebar di beberapa kelompok.

## Catatan awal sebelum pembaruan demo

Pada 26 November 2026, seluruh file Python berhasil diperiksa sintaksnya dengan Python 3.12. Lima fungsi tes dijalankan langsung dan lulus untuk nilai awal Article, singkatan dan batas kalimat, parser tempelan, CSV Latin-1 dengan satu baris kosong, serta aturan panjang ringkasan. Parser menerima 30 baris demo. Seluruh teks unik dan setiap topik memiliki 10 artikel.

Instalasi dependensi berhenti saat pip tidak menemukan distribusi Streamlit dalam lingkungan ini. Runtime target Python 3.11, suite pytest lengkap, TextRank, MiniLM, fallback TF-IDF, K-Means, label, PCA, antarmuka, URL dan waktu CPU belum terverifikasi. AC1–AC4 belum dinyatakan lulus. Belum tersedia screenshot, nilai silhouette aktual, atau bukti demo. Sebagian besar artikel demo pendek sehingga hasil ringkasan demo hanya satu kalimat.

Kontribusi anggota, modifikasi manual oleh mahasiswa, prompt aktual kelompok, publikasi GitHub dan presentasi memerlukan bukti dari kelompok.
