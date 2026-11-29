# NewsLens - Topik 4 AI5101

Aplikasi Streamlit untuk meringkas artikel berita Indonesia dengan TextRank, menemukan kelompok topik, dan melihat kedekatannya pada grafik PCA. Gunakan Python 3.11.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python -m streamlit run app.py
.\.venv\Scripts\python -m pytest tests -v
```

Pilih **Koleksi berita** untuk melihat arsip dan mengunduh CSV. Klik **Coba 30 berita contoh** untuk memproses koleksi. Di tab **Ringkasan artikel**, buka kelompok dan bandingkan ringkasan dengan **Lihat teks asli**. Setiap artikel koleksi memiliki tautan sumber, tanggal, dan kredit. Tab **Peta kelompok** menampilkan proyeksi PCA. Tab **Evaluasi topik** menampilkan distribusi artikel berlabel. Gunakan **Pengaturan analisis** untuk mengubah panjang ringkasan atau jumlah kelompok, lalu klik **Proses**.

Pilih **Artikel sendiri** untuk memakai URL, teks tempelan, atau unggahan CSV. Isi artikel berada pada kolom `text`. Pada input teks, tulis judul di baris pertama dan pisahkan artikel dengan baris `---`. Tab URL menerima satu alamat publik per baris.

Model MiniLM membutuhkan unduhan pada pemakaian pertama. Jika model gagal dimuat, aplikasi menggunakan TF-IDF. Mode otomatis membandingkan silhouette untuk k yang valid antara 3 dan 8. Pada batch kecil, gunakan paling banyak tiga kelompok sesuai jumlah vektor unik.

## Data dan kontribusi

Koleksi demo berisi petikan 30 artikel nyata dari VOA Indonesia dan Global Voices dalam bahasa Indonesia, dengan 10 artikel untuk setiap topik ekonomi, kesehatan, dan olahraga. Kolom `topic_actual` digunakan sesudah pengelompokan. [Keterangan sumber dan lisensi dataset](data/README.md). Lengkapi nama, NIM, peran dan kontribusi nyata setiap anggota sebelum pengumpulan. Simpan screenshot dari aplikasi yang benar-benar dijalankan dan catat prompt aktual di PROMPT_LOG.md. Model ringkasan yang diimplementasikan adalah TextRank.

## Isi proyek

app.py mengelola interaksi dan state. Modul di core menangani input, ringkasan, embedding, pengelompokan, label dan visualisasi. tests berisi skenario pemeriksaan. SPEC.md memuat spesifikasi teknis dan ketentuan praktikum. Lihat VERIFIKASI.md untuk hasil pemeriksaan yang telah dilakukan.
