# Dokumen Arsitektur & Pitch Proposal Produk Data (Phase 1)

**Mata Kuliah:** Analisis Big Data  
**Target Check-in:** Pertemuan 10 (Diumumkan Pertemuan 8, repositori dibagikan Pertemuan 9)  
**Nama Tim:** HaMaDi  
**Topik / Judul Produk Data:** E-Commerce Sales Analytics Dashboard

---

## 1. Problem Statement & Sasaran Pengguna (The Pitch)

### 1.1 Latar Belakang Masalah

Perkembangan perdagangan elektronik menghasilkan data transaksi dalam jumlah besar yang dapat dimanfaatkan untuk memahami aktivitas penjualan dan perilaku pelanggan. Data transaksi tersebut mencakup informasi mengenai produk yang dibeli, jumlah barang, waktu transaksi, harga produk, identitas pelanggan, serta negara asal pelanggan.

Namun, data transaksi yang tersimpan dalam bentuk tabel atau file CSV belum dapat memberikan gambaran bisnis secara langsung apabila tidak diolah dan disajikan dengan baik. Pengguna perlu melakukan pengolahan data secara manual untuk mengetahui perkembangan penjualan, produk yang paling diminati, kontribusi penjualan berdasarkan negara, serta pola transaksi pelanggan. Proses tersebut dapat membutuhkan waktu, terutama ketika data yang dianalisis memiliki lebih dari satu juta baris.

Berdasarkan permasalahan tersebut, kelompok HaMaDi mengusulkan pengembangan **E-Commerce Sales Analytics Dashboard**, yaitu produk data berupa dashboard analitik interaktif yang digunakan untuk mengolah dan menyajikan informasi transaksi penjualan e-commerce.

Produk ini menggunakan dataset Online Retail II yang memiliki 1.067.371 baris data dan delapan kolom utama. Data akan diproses menggunakan Polars, dianalisis menggunakan DuckDB, kemudian ditampilkan melalui Streamlit dengan visualisasi Plotly.

Melalui dashboard ini, pengguna dapat memperoleh informasi mengenai perkembangan penjualan berdasarkan waktu, produk dengan performa penjualan tertinggi, distribusi penjualan berdasarkan negara, serta karakteristik transaksi pelanggan. Dengan demikian, kumpulan data transaksi yang sebelumnya sulit dianalisis secara langsung dapat disajikan menjadi informasi yang lebih terstruktur, interaktif, dan mudah dipahami.

### 1.2 Target Pengguna (Target Audience)

Target pengguna utama E-Commerce Sales Analytics Dashboard meliputi:

1. **Pemilik dan Pengelola Bisnis E-Commerce:** Membantu memahami perkembangan penjualan, mengetahui produk yang memberikan kontribusi terbesar, serta mengevaluasi performa bisnis.
2. **Analis Data dan Analis Penjualan:** Membantu melakukan eksplorasi data transaksi, membandingkan performa penjualan berdasarkan waktu dan negara, serta menemukan pola transaksi.
3. **Tim Pemasaran:** Membantu mengidentifikasi produk yang banyak diminati dan memahami karakteristik pembelian pelanggan sebagai bahan pertimbangan dalam menentukan strategi pemasaran.
4. **Tim Operasional dan Persediaan:** Membantu mengetahui produk dengan volume penjualan tinggi sebagai bahan pertimbangan dalam perencanaan persediaan barang.

### 1.3 Nilai Tambah & Wawasan Utama

E-Commerce Sales Analytics Dashboard memberikan nilai tambah melalui penyajian data transaksi dalam bentuk visualisasi interaktif yang dapat disesuaikan dengan kebutuhan pengguna.

Beberapa wawasan yang dapat diperoleh melalui dashboard ini antara lain:

1. **Perkembangan Penjualan:** Mengetahui perubahan nilai penjualan berdasarkan periode harian, bulanan, dan tahunan.
2. **Performa Produk:** Mengidentifikasi produk dengan jumlah penjualan dan nilai pendapatan tertinggi.
3. **Distribusi Penjualan:** Mengetahui negara yang memberikan kontribusi terbesar terhadap aktivitas penjualan.
4. **Analisis Pelanggan:** Mengidentifikasi pelanggan berdasarkan nilai transaksi dan frekuensi pembelian, khususnya pelanggan yang memiliki Customer ID.
5. **Evaluasi Transaksi:** Mengetahui jumlah transaksi, nilai pembelian, serta transaksi pembatalan dan pengembalian barang yang tercatat dalam dataset.

Informasi tersebut dapat digunakan sebagai bahan pertimbangan dalam pengambilan keputusan bisnis, terutama terkait strategi penjualan, pemasaran, dan pengelolaan persediaan.

Dashboard ini berfokus pada analisis deskriptif terhadap data historis tahun 2009–2011. Oleh karena itu, produk tidak ditujukan untuk pemantauan transaksi secara real-time maupun prediksi penjualan masa depan.

---

## 2. Sumber Dataset & Skala Data

Dataset yang digunakan dalam pengembangan E-Commerce Sales Analytics Dashboard adalah Online Retail II. Dataset diperoleh melalui Kaggle dan merupakan distribusi salinan dataset yang berasal dari UCI Machine Learning Repository.

| Parameter | Keterangan |
|-----------|------------|
| **Nama Dataset** | Online Retail II |
| **Sumber Unduhan** | Kaggle |
| **Pembuat Dataset Kaggle** | mashlyn |
| **Link Kaggle** | https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci |
| **Sumber Dataset Asli** | UCI Machine Learning Repository |
| **Link UCI** | https://archive.ics.uci.edu/dataset/502/online+retail+ii |
| **Format Awal** | CSV |
| **Nama File** | online_retail_II.csv |
| **Jumlah Data** | 1.067.371 baris dan 8 kolom |
| **Ukuran File** | 94,85 MB |
| **Dimensi Waktu / Temporal** | 1 Desember 2009 – 9 Desember 2011 |
| **Cakupan Wilayah** | United Kingdom dan negara-negara lainnya |
| **Mata Uang** | Pound Sterling (GBP/£) |
| **Lisensi Dataset Asli** | Creative Commons Attribution 4.0 International (CC BY 4.0) |

### Fitur / Kolom Kunci

Dataset Online Retail II memiliki delapan kolom utama yang digunakan untuk kebutuhan analisis:

| No. | Nama Kolom | Tipe Data | Keterangan |
|-----|------------|-----------|------------|
| 1 | Invoice | String | Nomor invoice atau identitas transaksi. Nomor invoice yang diawali huruf C menunjukkan transaksi pembatalan. |
| 2 | StockCode | String | Kode unik produk yang dijual. |
| 3 | Description | String | Nama atau deskripsi produk. |
| 4 | Quantity | Integer | Jumlah produk dalam suatu transaksi. |
| 5 | InvoiceDate | Datetime | Tanggal dan waktu terjadinya transaksi. |
| 6 | Price | Float | Harga produk per unit dalam Pound Sterling. |
| 7 | Customer ID | String | Identitas pelanggan yang melakukan transaksi. |
| 8 | Country | String | Negara tempat pelanggan berada. |

Dataset ini dipilih karena memiliki jumlah data lebih dari satu juta baris, memiliki dimensi waktu, serta menyediakan informasi transaksi yang dapat digunakan untuk menganalisis penjualan, performa produk, distribusi penjualan berdasarkan negara, dan aktivitas pelanggan.

Dalam proses pengolahan, dataset akan melalui tahap pemeriksaan dan pembersihan data untuk menangani nilai kosong, data duplikat, transaksi pembatalan, jumlah barang negatif, serta nilai harga yang tidak valid. Hasil preprocessing selanjutnya akan disimpan dalam format Parquet agar dapat digunakan secara efisien oleh DuckDB untuk proses analisis.

**Catatan:** Jumlah 1.067.371 merupakan jumlah baris detail transaksi atau baris item invoice, bukan jumlah invoice unik. Jumlah invoice unik akan dihitung secara terpisah pada tahap analisis.

---

## 3. Diagram Arsitektur Data & Aliran Informasi

Arsitektur sistem dirancang menggunakan pendekatan pemrosesan data bertahap. Polars digunakan untuk membaca, membersihkan, dan mentransformasikan data mentah. Hasil pemrosesan disimpan dalam format Parquet agar dapat dibaca secara efisien oleh DuckDB untuk kebutuhan analisis.

Selanjutnya, pengguna dapat melakukan pemilihan filter melalui antarmuka Streamlit. Parameter filter tersebut diteruskan ke fungsi kueri DuckDB untuk mengambil dan mengolah data sesuai kebutuhan pengguna. Hasil kueri disimpan melalui mekanisme caching Streamlit sebelum ditampilkan menggunakan visualisasi Plotly.

### Diagram Arsitektur

```mermaid
flowchart TD
    A["Dataset Mentah Online Retail II<br/>CSV - 1.067.371 Baris"]
    B["Polars Data Processing<br/>Cleaning, Transformation, Validation"]
    C["Parquet Storage<br/>Data Hasil Preprocessing"]
    D["Streamlit Application<br/>Dashboard dan Filter Interaktif"]
    E["Query Parameters<br/>Tanggal, Negara, dan Produk"]
    F["DuckDB Analytics Engine<br/>SQL Query dan Agregasi"]
    G["Streamlit Caching Layer<br/>@st.cache_data"]
    H["Plotly Visualization<br/>Grafik dan KPI"]
    I["Hugging Face Spaces<br/>Docker Deployment"]

    A --> B
    B --> C
    C --> F
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

### Penjelasan Alur Arsitektur

1. **Dataset Mentah:** Data transaksi Online Retail II diperoleh dari Kaggle dengan sumber asli UCI Machine Learning Repository.
2. **Polars:** Melakukan pembersihan data, penyesuaian tipe data, pemeriksaan duplikasi, serta pembuatan fitur tambahan.
3. **Parquet Storage:** Menyimpan data hasil preprocessing dalam format Parquet agar lebih efisien untuk pembacaan data analitik.
4. **Streamlit:** Menyediakan antarmuka dashboard serta filter interaktif yang dapat digunakan pengguna.
5. **Query Parameters:** Meneruskan pilihan pengguna, seperti rentang tanggal, negara, dan produk, ke proses pengambilan data.
6. **DuckDB:** Melakukan pemrosesan kueri SQL, filter, agregasi, dan perhitungan indikator penjualan.
7. **Caching Layer:** Menyimpan hasil kueri agar proses pengambilan data tidak perlu dilakukan berulang kali ketika parameter yang sama digunakan.
8. **Plotly:** Menampilkan hasil analisis melalui grafik interaktif.
9. **Hugging Face Spaces:** Menjadi platform deployment agar dashboard dapat diakses secara online menggunakan Docker.

---

## 4. Rencana Pemrosesan Data & Strategi Caching

### 4.1 Peran DuckDB (SQL Engine)

DuckDB digunakan sebagai mesin analitik untuk melakukan pengolahan data transaksi menggunakan bahasa SQL. Data hasil preprocessing yang disimpan dalam format Parquet akan dibaca secara langsung oleh DuckDB tanpa harus memasukkan seluruh dataset ke dalam database server terpisah.

Beberapa operasi analitik yang akan dilakukan menggunakan DuckDB meliputi:

1. Membaca data hasil preprocessing secara langsung menggunakan fungsi `read_parquet()`.
2. Menghitung total pendapatan penjualan berdasarkan jumlah barang dikalikan harga per unit.
3. Menghitung jumlah transaksi berdasarkan nomor invoice unik yang valid.
4. Menghitung total unit produk yang terjual.
5. Mengelompokkan pendapatan berdasarkan periode harian, bulanan, dan tahunan.
6. Mengidentifikasi produk dengan pendapatan dan jumlah penjualan tertinggi.
7. Menganalisis kontribusi penjualan berdasarkan negara.
8. Menghitung rata-rata nilai transaksi atau Average Order Value (AOV).
9. Menganalisis perubahan pendapatan antarperiode menggunakan agregasi temporal dan window function.

Kueri akan menggunakan operasi SQL seperti `SELECT`, `WHERE`, `GROUP BY`, `ORDER BY`, `SUM`, `COUNT`, `AVG`, serta window function sesuai kebutuhan analisis.

Perhitungan pendapatan utama akan difokuskan pada transaksi penjualan reguler yang valid. Invoice pembatalan, jumlah barang negatif, dan nilai harga yang tidak valid akan ditangani secara terpisah agar tidak menyebabkan kesalahan dalam perhitungan indikator penjualan.

### 4.2 Peran Polars (Transformasi Data)

Polars digunakan sebagai library pemrosesan data untuk melakukan preprocessing sebelum data dianalisis menggunakan DuckDB.

Penggunaan Polars direncanakan melalui pendekatan LazyFrame agar proses transformasi dapat dilakukan secara lebih efisien.

Beberapa operasi yang akan dilakukan meliputi:

1. Membaca dataset CSV dan memeriksa struktur serta tipe data setiap kolom.
2. Mengidentifikasi dan menangani nilai kosong pada kolom Description dan Customer ID sesuai kebutuhan analisis.
3. Memeriksa data duplikat untuk menghindari perhitungan transaksi yang berulang.
4. Mengubah kolom InvoiceDate menjadi format datetime.
5. Menyesuaikan tipe data Quantity, Price, Invoice, StockCode, dan Customer ID.
6. Membuat kolom tambahan berupa nilai penjualan dengan rumus:

   `Sales = Quantity × Price`

7. Mengidentifikasi transaksi pembatalan melalui nomor invoice yang diawali huruf C.
8. Memberikan penanda pada data dengan jumlah barang negatif atau harga tidak valid.
9. Memisahkan atau memberikan penanda pada transaksi pembatalan dan pengembalian agar dapat dianalisis secara terpisah.
10. Menyimpan hasil preprocessing ke dalam format Parquet untuk digunakan oleh DuckDB.

Data transaksi yang memiliki Customer ID kosong tetap dapat digunakan dalam analisis penjualan secara keseluruhan apabila informasi transaksinya valid. Namun, data tersebut tidak digunakan dalam analisis yang membutuhkan identifikasi pelanggan.

Proses pembersihan tidak akan menghapus seluruh data bermasalah secara otomatis. Setiap keputusan pembersihan akan disesuaikan dengan kebutuhan analisis dan didokumentasikan agar informasi yang masih memiliki nilai analitik tidak hilang.

### 4.3 Strategi Optimasi Memori & Caching Streamlit

Untuk menjaga performa aplikasi ketika memproses lebih dari satu juta baris data, beberapa strategi optimasi akan diterapkan:

1. **Penggunaan Format Parquet:** Data hasil preprocessing disimpan dalam format Parquet agar pembacaan data dapat dilakukan secara lebih efisien dibandingkan membaca CSV secara berulang.
2. **Pemrosesan LazyFrame:** Polars menggunakan LazyFrame untuk mengoptimalkan tahapan transformasi data sebelum dieksekusi.
3. **DuckDB Query Optimization:** Kueri SQL digunakan untuk melakukan filter dan agregasi langsung pada data Parquet sehingga tidak perlu memuat seluruh data mentah ke dalam memori aplikasi.
4. **Streamlit Caching:** Menggunakan dekorator `@st.cache_data` pada fungsi kueri analitik agar hasil pemrosesan dapat digunakan kembali ketika parameter filter tidak berubah.
5. **Pengelolaan Session State:** Streamlit session state hanya digunakan untuk menyimpan kondisi interaksi pengguna, seperti pilihan filter, bukan untuk menyimpan seluruh dataset mentah.
6. **Pembatasan Data Visualisasi:** Grafik dan tabel hanya menampilkan hasil agregasi atau data yang telah difilter agar penggunaan memori tetap terkendali.

Dengan strategi tersebut, aplikasi diharapkan dapat memberikan respons yang baik ketika pengguna mengubah filter tanggal, negara, maupun pilihan produk.

---

## 5. Rencana Tampilan Dashboard (Wireframe & Fitur UI)

Dashboard dirancang dengan tampilan sederhana dan informatif agar pengguna dapat memahami kondisi penjualan tanpa harus membaca data transaksi secara manual.

### 5.1 Header & Key Metrics KPI

Bagian atas dashboard menampilkan judul produk dan empat kartu indikator utama:

1. **Total Revenue:** Total nilai penjualan dalam Pound Sterling (GBP).
2. **Total Transactions:** Jumlah invoice unik dari transaksi penjualan yang valid.
3. **Total Units Sold:** Jumlah keseluruhan unit produk yang terjual.
4. **Average Order Value (AOV):** Rata-rata nilai penjualan untuk setiap invoice transaksi yang valid.

Perhitungan indikator penjualan reguler akan menggunakan transaksi yang telah memenuhi aturan validasi dan tidak termasuk invoice pembatalan. Data pembatalan atau pengembalian akan disajikan secara terpisah.

### 5.2 Filter Interaktif (Sidebar)

Dashboard menyediakan beberapa filter untuk mempermudah pengguna melakukan eksplorasi data:

1. **Date Range:** Memilih rentang tanggal transaksi.
2. **Country:** Memilih negara berdasarkan lokasi pelanggan.
3. **Product:** Mencari atau memilih produk berdasarkan StockCode atau Description.
4. **Transaction Status:** Memilih jenis transaksi, seperti penjualan reguler atau transaksi pembatalan dan pengembalian yang telah diidentifikasi.

Filter tersebut akan memengaruhi hasil KPI, grafik, dan tabel yang ditampilkan pada dashboard.

### 5.3 Panel Visualisasi Utama

Dashboard direncanakan memiliki empat bagian analisis:

**Tab 1 — Sales Overview & Temporal Trends**

Menampilkan perkembangan penjualan berdasarkan waktu melalui line chart. Pengguna dapat melihat perubahan pendapatan harian dan bulanan, serta membandingkan performa penjualan antarperiode. Grafik juga dapat dilengkapi dengan range slider untuk memudahkan pengguna memilih periode analisis.

**Tab 2 — Product Performance & Sales Distribution**

Menampilkan performa produk melalui bar chart yang memperlihatkan sepuluh produk dengan pendapatan tertinggi dan jumlah penjualan terbanyak. Bagian ini juga menyediakan box plot untuk melihat distribusi nilai transaksi serta membantu mengidentifikasi kemungkinan pencilan atau outlier.

**Tab 3 — Country & Customer Analysis**

Menampilkan distribusi pendapatan berdasarkan negara melalui bar chart serta analisis pelanggan berdasarkan jumlah transaksi dan nilai pembelian. Analisis pelanggan hanya menggunakan data yang memiliki Customer ID.

**Tab 4 — Transaction Details & Data Quality**

Menampilkan tabel transaksi berdasarkan filter yang dipilih pengguna. Bagian ini juga menyajikan informasi mengenai transaksi pembatalan, pengembalian, nilai kosong, dan permasalahan kualitas data. Pengguna dapat mengunduh hasil data yang telah difilter dalam format CSV.

**Catatan visualisasi:** Dataset hanya menyediakan informasi negara dan tidak memiliki koordinat geografis seperti latitude dan longitude. Oleh karena itu, analisis wilayah menggunakan grafik berdasarkan negara, bukan peta koordinat atau peta persebaran geografis.

---

## 6. Pembagian Tugas & Tanggung Jawab Anggota Tim

Pengembangan E-Commerce Sales Analytics Dashboard dilakukan oleh tiga anggota kelompok HaMaDi. Pembagian tanggung jawab disesuaikan dengan komponen utama sistem agar setiap anggota memiliki kontribusi teknis yang jelas dan seimbang.

| Anggota Tim | Peran | Tanggung Jawab Utama |
|-------------|-------|----------------------|
| **Luqmanul Hakim (Ketua)** | Lead Architect & Data Pipeline | Menentukan rancangan arsitektur, akuisisi dan eksplorasi dataset, preprocessing menggunakan Polars, validasi data, penyimpanan Parquet, serta koordinasi integrasi proyek dan Docker. |
| **Marcellio Maulana Cholik** | Backend Query / DuckDB Engineer | Mengembangkan kueri analitik menggunakan DuckDB dan SQL, membuat perhitungan KPI, agregasi penjualan, analisis produk dan pelanggan, serta mengoptimalkan kueri dan caching. |
| **Dino Ibnu Zein** | Frontend Streamlit / Visualization Engineer | Mengembangkan antarmuka dashboard menggunakan Streamlit, membuat visualisasi interaktif dengan Plotly, menambahkan filter, mengintegrasikan hasil analisis, serta membantu deployment ke Hugging Face Spaces. |

Ketiga anggota bertanggung jawab untuk melakukan pengujian, integrasi, dokumentasi, dan persiapan presentasi secara bersama-sama. Setiap anggota juga wajib memahami keseluruhan alur sistem dan mampu menjelaskan bagian yang dikerjakannya.

---

## Referensi Dataset

Chen, D. (2012). *Online Retail II* [Dataset]. UCI Machine Learning Repository. https://doi.org/10.24432/C5CG6D.

Kaggle. (n.d.). *Online Retail II UCI*. https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci.