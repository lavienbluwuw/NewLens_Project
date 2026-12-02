<img width="569" height="119" alt="image" src="https://github.com/user-attachments/assets/10348f90-7c04-4723-af99-2ff5c621c385" /># NewsLens · AI5101 Topik 4

NewsLens membantu pembaca membandingkan berita Indonesia. Masukkan URL, tempel teks, atau unggah CSV untuk melihat ringkasan TextRank, kelompok topik, dan peta kedekatan artikel. [Buka aplikasi Streamlit](https://lavienbluwuw-newlens-project-app-nq2f70.streamlit.app/)

![Beranda NewsLens dengan pintasan URL dan unggahan CSV](docs/beranda.jpg)

## Kelompok 2 · Anggota dan peran

| Nama | NIM | Peran | Kontribusi utama |
|---|---|---|---|
| Khansa Adilla Reva | 28426012 | Product Owner · Prompt Engineer | Menyusun [SPEC.md](SPEC.md) pada 26 November 2026 sebelum coding dimulai; Fitur 1–2 (input URL/teks/CSV, ringkasan TextRank): pemecah kalimat untuk singkatan Indonesia, CSV pemisah `;`/tab, CSV kosong dan duplikat, pesan error URL; perbaikan label kelompok sesuai SPEC F4 (prompt log entri 31–33, 37) |
| Varraz Hazzandra Abrar | 28426011 | Reviewer & Tester  | Fitur 5–6 (tampilan per kelompok, visualisasi PCA 2D); pengelolaan [PROMPTS.md](PROMPTS.md) dan [PROMPT_LOG.md](PROMPT_LOG.md); audit dan perbaikan edge-case (entri 34–36) |
| Yahya Aliman Aidil Basith | 28426008 | Prompt Engineer · Integrator | Implementasi awal aplikasi bersama Claude Code (P01–P20, prompt log entri 1–30); pengelolaan repositori dan deployment Streamlit; Fitur 3–4 (representasi teks, K-Means/Spherical K-Means, pelabelan topik); skenario uji dan pencatatan bug |

## Alat LLM yang digunakan

| Alat | Digunakan untuk |
|---|---|
| Claude Code | Pengerjaan bertahap P01–P20: analisis kebutuhan, skeleton, modul `core/`, dataset, antarmuka Streamlit (entri 1–30) |
| Claude (claude.ai) | Analisis dan perbaikan Fitur 1–2, perbaikan label kelompok (entri 31–33, 37); code review dan audit Fitur 5–6 (entri 34, 36) |
| Gemini | Troubleshooting lingkungan `pytest` di Windows (entri 35) |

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

Label kelompok pada mode Otomatis, Manual, dan Spherical K-means memakai tiga kata kunci c-TF-IDF teratas (SPEC F4). Nama tema dipakai hanya bila salah satu dari tiga kata kunci teratas termasuk kata tema.

## Data, metode, dan bukti

Dataset demo memuat petikan VOA Indonesia dan Global Voices, masing-masing 10 artikel ekonomi, kesehatan, dan olahraga. Model menerima judul serta isi artikel. Label acuan hanya dipakai setelah clustering untuk evaluasi. MiniLM memerlukan unduhan awal. Saat model gagal dimuat, aplikasi menggunakan TF-IDF. [Sumber dan lisensi](data/README.md)

`app.py` mengelola antarmuka. Modul dalam `core/` menangani ekstraksi, ringkasan, embedding, K-Means, c-TF-IDF, dan PCA. [Spesifikasi](SPEC.md) · [Hasil uji AC1–AC4](VERIFIKASI.md) · [Prompt log](PROMPT_LOG.md)
