# NewsLens · AI5101 Topik 4

NewsLens membantu pembaca membandingkan berita Indonesia. Masukkan URL, tempel teks, atau unggah CSV untuk melihat ringkasan TextRank, kelompok topik, dan peta kedekatan artikel. [Buka aplikasi Streamlit](https://lavienbluwuw-newlens-project-app-nq2f70.streamlit.app/)

![Beranda NewsLens dengan pintasan URL dan unggahan CSV](docs/beranda.jpg)

## Demo dalam tiga langkah

1. Klik **Coba 30 berita contoh**. Lihat metode embedding, jumlah artikel valid, dan jumlah kelompok. Pemrosesan pertama memuat model.
2. Pada **Ringkasan artikel**, buka satu kelompok dan aktifkan **Lihat teks asli**. Bandingkan nomor kalimat terpilih dengan teks. Untuk menguji panjang, ubah **Maksimum kalimat per ringkasan** di **Pengaturan analisis**, lalu klik **Proses**.
3. Buka **Evaluasi topik** untuk membandingkan kelompok dengan label acuan, lalu **Peta kelompok** untuk memeriksa judul pada grafik. Pencarian pada tab ringkasan juga menyaring baris yang diunduh melalui **Unduh hasil CSV**.

Dari beranda, **Masukkan URL berita** menerima satu URL publik per baris. **Unggah file CSV** menerima kolom wajib `text` dan kolom opsional `title`, `url`. Melalui **Artikel sendiri**, pilih **Teks** untuk menempel judul di baris pertama dan isi pada baris berikutnya. Pisahkan artikel dengan satu baris `---`. Pilih **Gabungan** untuk memproses beberapa jenis masukan bersama.

## Menjalankan di Windows

Gunakan Python 3.11 dari folder proyek.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m streamlit run app.py
.\.venv\Scripts\python -m pytest tests -v
```

## Metode pengelompokan

Demo memakai **Tema tetap** secara bawaan. MiniLM membandingkan isi artikel dengan deskripsi Ekonomi, Kesehatan, dan Olahraga menggunakan kemiripan kosinus. Jika MiniLM tidak tersedia, aplikasi memakai TF-IDF. Mode ini mengklasifikasikan artikel ke tema yang telah ditetapkan. Pilihan **Otomatis** dan **Manual** memakai K-means untuk menemukan kelompok dari data. Untuk pengelompokan, MiniLM merata-ratakan embedding paragraf dalam setiap artikel. Pilihan **Spherical K-means** menggunakan kemiripan kosinus. Pada data berlabel, tab **Evaluasi topik** membandingkan kedua algoritme pada jumlah kelompok yang sama. Perbandingan menggunakan ARI dan silhouette Euclidean. Kolom topik acuan hanya digunakan untuk evaluasi.

## Data, metode, dan bukti

Dataset demo memuat petikan VOA Indonesia dan Global Voices, masing-masing 10 artikel ekonomi, kesehatan, dan olahraga. Model menerima judul serta isi artikel. Label acuan hanya dipakai setelah clustering untuk evaluasi. MiniLM memerlukan unduhan awal. Saat model gagal dimuat, aplikasi menggunakan TF-IDF. [Sumber dan lisensi](data/README.md)

`app.py` mengelola antarmuka. Modul dalam `core/` menangani ekstraksi, ringkasan, embedding, K-Means, c-TF-IDF, dan PCA. [Spesifikasi](SPEC.md) · [Hasil uji AC1–AC4](VERIFIKASI.md) · [Prompt log Claude Code](PROMPT_LOG.md)
