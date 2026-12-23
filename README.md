---
title: Kios Piksel — Dashboard Penjualan Online Retail II
emoji: 🏪
colorFrom: yellow
colorTo: red
sdk: docker
app_port: 8501
pinned: false
---

# Kios Piksel — Dashboard Penjualan Online Retail II

Tim HaMaDi · Tugas 2 Analisis Big Data

Kios Piksel menampilkan pendapatan, transaksi, unit terjual, dan nilai rata-rata pesanan dalam pound sterling. Pilih negara, produk, rentang tanggal, atau status untuk menelusuri penjualan. Kosongkan pilihan negara dan produk untuk melihat semuanya.

## Menjalankan aplikasi

Ekstrak seluruh proyek, termasuk folder `assets`, `src`, dan `.streamlit`. Buka terminal di folder yang memuat `app.py`. Jalankan kedua perintah ini pada penggunaan pertama.

```powershell
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Untuk penggunaan berikutnya cukup jalankan perintah kedua. Buka [localhost pada port 8501](http://localhost:8501) jika browser belum terbuka. Apabila port sudah terpakai, tambahkan `--server.port 8502` pada perintah kedua.

**Data demo** menandai 24.000 baris sintetis bawaan. Untuk menggunakan data sendiri, letakkan Parquet yang telah dibersihkan di `data/processed/online_retail_clean.parquet` lalu pilih **Muat ulang data**. Aplikasi juga menerima lokasi file dari variabel lingkungan `DATA_PATH`. Skema kolom dijelaskan pada bagian dataset di bawah.

## Membaca tampilan

- **Ringkasan** menampilkan tren dan lima produk dengan pendapatan tertinggi. Garis biru mengikuti sumbu kiri dalam GBP, sedangkan batang hijau mengikuti sumbu kanan untuk jumlah transaksi. Geser pemilih waktu di bawah grafik untuk memperbesar bagian tertentu. Filter tanggal di panel kiri berlaku untuk seluruh tab.
- **Produk** mengurutkan produk berdasarkan pendapatan. Grafik sebaran memakai baris terbaru dari tabel transaksi. Arahkan kursor ke sebuah batang untuk membaca nama lengkap dan kode produk.
- **Negara & pelanggan** menampilkan kontribusi negara dan pelanggan berpendapatan tertinggi yang memiliki ID. Ukuran lingkaran menunjukkan volume unit.
- **Detail transaksi** memuat indikator kualitas untuk semua status pada rentang, negara, dan produk terpilih. Tabel dan CSV mengikuti filter status serta batas baris yang sama.

Gunakan **Atur ulang filter** untuk kembali ke tampilan awal. **Muat ulang data** menyegarkan cache kueri. Di HP, buka panel filter melalui tombol panah di kiri atas.

## Memasang di repositori yang sudah ada

Salin isi folder ini ke akar proyek dengan tetap menyimpan folder `.git` dan dataset lokal. Pastikan `.streamlit/config.toml`, seluruh `assets/`, dan kedua modul `src/kios_ui.py` dan `src/kios_charts.py` ikut masuk. Huruf Jersey 10 dan Nunito Sans dimuat secara lokal. Lisensinya ada di `assets/fonts/`.

Untuk menjalankan pengujian gunakan `python -m pytest -q`. Tampilan ini diuji dengan Python 3.12, Streamlit 1.69.0 dan Plotly 7.2.0.

---

## Informasi Umum

| Parameter | Keterangan |
|-----------|------------|
| **Tipe Tugas** | Kelompok (2–3 Mahasiswa) |
| **Diumumkan** | Pertemuan 8 (Phase 1); repositori dibagikan Pertemuan 9 |
| **Platform Pengumpulan** | GitHub (fork dari [`UMM-GURU/tugas2-abd-2026`](https://github.com/UMM-GURU/tugas2-abd-2026)) & HuggingFace Spaces |
| **Bobot Penilaian** | 35% dari Nilai Akhir Mata Kuliah |
| **Deadline Final** | Minggu 14 |

---

## Tahapan Milestone Pengerjaan (Incremental Milestones)

| Fase | Diberikan | Target Check-in | Deliverable Utama |
|------|:---------:|:---------------:|-------------------|
| **Phase 1: Pitch dan Architecture** | Pertemuan 8 | Pertemuan 10 | Pembentukan tim, fork repositori dan pengisian `identitas.md`, pengajuan proposal topik dan skema arsitektur data di `docs/architecture.md`. |
| **Phase 2: Data Pipeline dan Query Engine** | Pertemuan 10 | Pertemuan 11 | Integrasi DuckDB/Polars backend, skrip ekstraksi data dan caching efisien siap dihubungkan ke Streamlit. |
| **Phase 3: Streamlit UI dan Staging Space** | Pertemuan 11 | Pertemuan 12 | Prototype dashboard live di HuggingFace Spaces (staging), pengujian interaktivitas widget dan chart Plotly. |
| **Final Release dan Presentasi** | Pertemuan 12 | Minggu 14 | Final deployment production, video demo 3–5 menit, penyelesaian laporan `README.md`. Presentasi tim bergiliran mulai Minggu 12/13, selesai paling lambat Minggu 14. |

---

## Persiapan GitHub

### 1. Fork Repositori Tugas (oleh satu anggota)

Salah satu anggota (ketua kelompok) melakukan fork repositori berikut ke akun GitHub-nya:

https://github.com/UMM-GURU/tugas2-abd-2026

1. Login ke GitHub dan buka repositori di atas.
2. Klik tombol **Fork** di pojok kanan atas.
3. Hasil fork akan berada di `https://github.com/USERNAME-KETUA/tugas2-abd-2026`.

### 2. Tambahkan Anggota Lain sebagai Collaborator

Pada repositori hasil fork, buka **Settings → Collaborators → Add people**, lalu undang akun GitHub anggota lain. Setiap anggota wajib menerima undangan tersebut agar dapat melakukan push.

### 3. Clone Repositori

Setiap anggota melakukan clone repositori hasil fork milik ketua:

```bash
git clone https://github.com/USERNAME-KETUA/tugas2-abd-2026.git
cd tugas2-abd-2026
```

### 4. Isi `identitas.md`

Isi nama, NIM, dan akun GitHub seluruh anggota pada file [`identitas.md`](identitas.md), lalu commit dan push sebagai commit pertama kelompok:

```bash
git add identitas.md
git commit -m "Isi identitas kelompok"
git push origin main
```

Kontribusi setiap anggota dinilai dari riwayat commit, jadi pastikan akun GitHub yang dicantumkan sama dengan akun yang digunakan untuk commit.

---

## Anggota Kelompok dan Peran

Identitas lengkap (nama, NIM, akun GitHub) dicantumkan di [`identitas.md`](identitas.md). Tabel berikut menjelaskan pembagian peran:

| No | Nama | Peran / Kontribusi Utama |
|:--:|------|--------------------------|
| 1 | [Luqmanul Hakim] | Lead Architect / Data Pipeline |
| 2 | [Marcellio Maulana Cholik] | Backend Query / DuckDB Engine |
| 3 | [Dino Ibnu Zein] | Frontend Streamlit / Visualisasi |

---

## Tautan Produk Data

- **Live Dashboard (HuggingFace Spaces):** `https://huggingface.co/spaces/[username_hf]/[nama_app]`
- **Video Demo (3–5 Menit):** `https://youtu.be/[video_id]` atau Google Drive Link

---

## Prasyarat dan Menjalankan Dashboard Secara Lokal

### Dataset yang Digunakan Dashboard

Letakkan Parquet hasil preprocessing di `data/processed/online_retail_clean.parquet`, atau tetapkan variabel lingkungan `DATA_PATH` ke lokasi file tersebut. File harus memiliki kolom `invoice`, `stock_code`, `description`, `quantity`, `invoice_date`, `price`, `customer_id`, dan `country`.

Jika Parquet produksi belum tersedia, aplikasi otomatis membuat **data demo sintetis** di direktori temporary. Fallback ini memungkinkan prototype UI dan interaksi Phase 3 dipreview tanpa memasukkan dataset besar ke Git. Untuk deployment HuggingFace Spaces, sediakan Parquet di image/container atau konfigurasi `DATA_PATH` pada Space.

### Fitur Dashboard Phase 3

- Sidebar filter rentang tanggal, negara, produk, status transaksi, agregasi tren, dan batas tampilan data.
- KPI total pendapatan, jumlah transaksi, unit terjual, dan average order value.
- Visualisasi Plotly untuk tren pendapatan, performa produk, distribusi transaksi, kontribusi negara, dan pelanggan bernilai tinggi.
- Tabel detail transaksi, indikator kualitas data, tombol refresh cache, serta unduhan CSV hasil filter.

### Menjalankan di Lingkungan Docker
```bash
docker build -t bigdata-dashboard .
docker run -p 8501:8501 bigdata-dashboard
```

---

## Struktur Folder Repositori

```text
.
├── .streamlit/config.toml       # Tema dasar Streamlit
├── assets/                     # CSS, ikon piksel dan font lokal
├── .github/
│   └── workflows/
│       └── lint_check.yml       # Pemeriksaan otomatis GitHub Actions
├── data/
│   └── README.md                # Petunjuk pengunduhan dataset besar
├── docs/
│   └── architecture.md          # Dokumen Pitch & Arsitektur Data Product (Phase 1)
├── src/
│   ├── kios_ui.py              # Judul, indikator, peringkat dan gaya
│   ├── kios_charts.py          # Grafik interaktif dan ringkasan periode
│   └── queries.py               # Modul kueri DuckDB dan transformasi Polars
├── app.py                       # Skrip utama aplikasi Streamlit
├── Dockerfile                   # Konfigurasi container
├── identitas.md                 # Nama, NIM, dan akun GitHub anggota
├── requirements.txt             # Daftar pustaka Python
└── README.md                    # Laporan utama proyek tim
```

---

## Pernyataan Penggunaan AI (AI Disclosure Statement)

Wajib diisi oleh seluruh kelompok:
- **Apakah menggunakan AI (ChatGPT / Claude / GitHub Copilot / LLM lain)?** [Ya / Tidak]
- **Jika Ya, sebutkan alat yang digunakan:** [Sebutkan alat]
- **Komponen mana yang dibantu AI:** [Misal: saran kueri SQL window function, perbaikan CSS layout]
- **Komitmen Tim:** Seluruh anggota tim memahami sepenuhnya kode yang diserahkan dan bertanggung jawab penuh atas integritas serta fungsionalitas aplikasi saat evaluasi/presentasi.
