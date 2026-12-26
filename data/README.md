# Panduan Dataset — Tugas 2 (Data Product)

Folder ini digunakan untuk menempatkan dataset Online Retail II
yang digunakan dalam dashboard analitik Kios Piksel oleh
kelompok HaMaDi.

> **PENTING:** Jangan pernah melakukan `git commit` atau `git push`
> file dataset besar (>100MB) langsung ke repository GitHub!
> File data besar harus diabaikan melalui `.gitignore`.

---

## Informasi Dataset Kelompok

- **Nama Dataset:** Online Retail II
- **Sumber Data:** [Kaggle — Online Retail II UCI](https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci)
- **Sumber Data Asli:** [UCI Machine Learning Repository](https://archive.ics.uci.edu/dataset/502/online+retail+ii)
- **Ukuran File Mentah:** 94,85 MB
- **Jumlah Baris:** 1.067.371 baris
- **Jumlah Kolom:** 8 kolom
- **Format File Mentah:** CSV
- **Format Data Dashboard:** Parquet
- **Periode Data:** 1 Desember 2009 – 9 Desember 2011
- **Mata Uang:** Pound Sterling (GBP)
- **Lisensi Dataset Asli:** Creative Commons Attribution 4.0 International (CC BY 4.0)

Dataset memenuhi persyaratan Tugas 2 Analisis Big Data karena
memiliki lebih dari satu juta baris data.

---

## Instruksi Pengunduhan & Penyiapan Data

Dataset dapat diunduh secara manual melalui Kaggle atau
menggunakan Kaggle CLI.

### 1. Instalasi Kaggle CLI

```bash
python -m pip install kaggle
```

Pastikan autentikasi akun Kaggle telah dikonfigurasi sebelum
menjalankan perintah pengunduhan.

### 2. Pengunduhan Dataset

Jalankan perintah berikut dari direktori utama proyek:

```bash
kaggle datasets download -d mashlyn/online-retail-ii-uci -p data/raw --unzip
```

### 3. Penyiapan Dataset

Dataset mentah disimpan pada folder `data/raw/`.

Tahapan penyiapan dataset meliputi:

1. Pemeriksaan struktur dan tipe data.
2. Pemeriksaan missing value dan data duplikat.
3. Penyesuaian nama kolom dan format tanggal transaksi.
4. Identifikasi transaksi pembatalan dan pengembalian barang.
5. Pemeriksaan jumlah barang dan harga produk.
6. Penyimpanan hasil preprocessing dalam format Parquet.

Tempatkan file Parquet hasil preprocessing pada lokasi berikut:

```text
data/processed/online_retail_clean.parquet
```

Dashboard akan membaca file tersebut menggunakan DuckDB.
Polars digunakan untuk mendukung pemrosesan data, sedangkan
Streamlit dan Plotly digunakan untuk visualisasi interaktif.

Apabila file Parquet belum tersedia, aplikasi menggunakan
data sintetis khusus demonstrasi yang terdiri dari 24.000 baris.

---

## Skema Struktur Kolom Data

| Nama Kolom Asli | Kolom Parquet | Tipe Data | Deskripsi Makna Bisnis |
|-----------------|---------------|-----------|------------------------|
| `Invoice` | `invoice` | String | Nomor unik invoice transaksi. |
| `StockCode` | `stock_code` | String | Kode identifikasi produk. |
| `Description` | `description` | String | Nama atau deskripsi produk. |
| `Quantity` | `quantity` | Integer | Jumlah barang dalam transaksi. |
| `InvoiceDate` | `invoice_date` | Datetime | Tanggal dan waktu transaksi. |
| `Price` | `price` | Float64 | Harga produk per unit dalam GBP. |
| `Customer ID` | `customer_id` | String | Identitas unik pelanggan. |
| `Country` | `country` | String | Negara asal pelanggan. |

Nilai penjualan dihitung menggunakan rumus:

`Sales = Quantity × Price`

Nilai tersebut digunakan untuk menghitung pendapatan,
performa produk, kontribusi negara, dan nilai rata-rata pesanan.

---

## Referensi

- Chen, D. (2012). Online Retail II. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D
- Kaggle. Online Retail II UCI. https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci