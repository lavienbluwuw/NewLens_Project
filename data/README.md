# Koleksi berita NewsLens

Koleksi ini berisi petikan 30 artikel arsip berbahasa Indonesia yang pernah diterbitkan oleh VOA Indonesia (15 artikel) dan Global Voices dalam bahasa Indonesia (15 artikel). Periode publikasi adalah April 2009 hingga Maret 2025. Setiap topik memuat 10 artikel dan mencakup kedua penerbit. Liputan meliputi peristiwa di Indonesia dan negara lain.

## Isi CSV

Satu baris mewakili satu artikel. Kolom `title`, `published_at` dan `url` merujuk ke judul, tanggal publikasi dan halaman artikel pada situs penerbit. Kolom `source`, `author`, `translator`, `license`, dan `license_url` menyimpan atribusi serta ketentuan penggunaan teks. Kolom penerjemah kosong bila tidak ada kredit penerjemah yang diambil dari halaman sumber. Tanggal menggunakan format tahun-bulan-hari.

Kolom `text` berisi petikan paragraf dari halaman berbahasa Indonesia. Ekstraksi mempertahankan urutan dan ejaan penerbit, melepas pemformatan HTML serta merapikan spasi. Judul bagian, materi yang disematkan, keterangan media, paragraf yang sangat pendek dan pengantar kutipan dapat dilewati. Panjang petikan bervariasi. Halaman yang ditautkan memuat konteks dan versi lengkap. Ringkasan TextRank dibuat oleh aplikasi saat analisis.

## Atribusi dan penggunaan

- Teks Global Voices diambil dari liputan kontributornya. Setiap baris menyertakan kredit penulis dan penerjemah sebagaimana tercantum. [Pedoman penerbitan ulang Global Voices](https://globalvoices.org/about/global-voices-attribution-policy/) dan [lisensi CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).
- Petikan VOA Indonesia diambil dari artikel berbyline wartawan VOA. Ketentuan domain publik VOA berlaku untuk karya yang diproduksi secara eksklusif oleh VOA. Koleksi ini memakai teks dan mengecualikan foto, klip serta artikel berbyline kantor berita. [Ketentuan VOA](https://www.voanews.com/p/5338.html).

## Penggunaan untuk evaluasi

`topic_actual` adalah satu topik acuan yang dipilih untuk evaluasi kelas, berdasarkan isi utama tiap artikel. Artikel dapat membahas lebih dari satu isu. Judul dan petikan menjadi masukan model. Setelah K-Means menghasilkan kelompok, aplikasi menghitung distribusi topik acuan di setiap kelompok. Hasil ini berlaku untuk koleksi terkurasi yang kecil, dengan jumlah sama per topik.
