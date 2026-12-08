# 📦 LogiRoute Engine - SmartLogistics Hub (CLI Prototype)

**LogiRoute Engine** adalah program simulasi manajemen gudang pintar berbasis konsol (*Command Line Interface* / CLI) yang dikembangkan menggunakan bahasa pemrograman Python. Proyek ini mengimplementasikan berbagai struktur data dan algoritma fundamental untuk mengelola inventaris paket, pemetaan rak, pencarian cepat, navigasi robot pengangkut (*Automated Guided Vehicle* / AGV), hingga analisis kinerja algoritma secara empiris.

---

## ✨ Fitur & Modul Utama

Program ini dibagi menjadi beberapa modul fungsional yang merepresentasikan alur kerja logistik gudang modern:

1. **Modul 1: Registrasi & Validasi Paket (*Intake Gate*)**
   * Pemeriksaan kelayakan fisik paket (hanya menerima paket dengan kondisi `Baik`).
   * Validasi ketat terhadap keunikan `kode_barang`, kategori produk, berat (`> 0 kg`), dan format tanggal kedaluwarsa (`MM/DD/YYYY`).
   * Pembuatan nomor resi unik 5 digit secara otomatis dan pemetaan rak tujuan berdasarkan kategori barang.
   * Penyimpanan data persisten otomatis ke dalam file `data_paket_gudang.csv`.

2. **Modul 2: Custom Hash Table (*Separate Chaining*)**
   * Implementasi struktur data *Hash Table* mandiri tanpa pustaka pihak ketiga dengan kapasitas *bucket* prima (`M = 13`).
   * Penanganan tabrakan (*collision*) menggunakan teknik *Separate Chaining*.
   * Visualisasi isi setiap *slot*, rantai data (*chaining*), jumlah tabrakan, dan perhitungan *Load Factor* ($\alpha = N/M$).

3. **Modul 3: Algoritma Pengurutan (*Sorting*)**
   * **Bubble Sort**: Mengurutkan paket berdasarkan berat (`berat_kg`) dari yang paling ringan ke terberat.
   * **Selection Sort**: Mengurutkan paket berdasarkan tanggal kedaluwarsa (`expired_date`) terdekat untuk mendukung sistem *First-Expired, First-Out* (FEFO).
   * **Quick Sort (Rekursif)**: Mengurutkan paket secara cepat berdasarkan `resi_id` sebagai prasyarat sebelum menjalankan *Binary Search*.

4. **Modul 4: Algoritma Pencarian (*Searching*)**
   * **Linear Search**: Mencari paket berdasarkan kata kunci parsial pada `nama_barang`.
   * **Binary Search**: Mencari paket secara presisi menggunakan 5 digit `resi_id` (dilengkapi validasi otomatis untuk mengurutkan data terlebih dahulu jika belum terurut).

5. **Modul 5: Navigasi & Inspeksi Gudang (*Graph Traversal*)**
   * Representasi denah zona gudang (`A` hingga `G`) menggunakan struktur data *Undirected Graph*.
   * **Breadth-First Search (BFS)**: Menghitung rute terpendek (*shortest path* berdasarkan jumlah *hop*) bagi AGV dari *Dock Penerimaan (Zona A)* menuju zona atau nomor rak tujuan.
   * **Depth-First Search (DFS)**: Melakukan tur patroli inspeksi menyeluruh ke seluruh lorong gudang dari *Zona A* sekaligus mendeteksi apakah terdapat zona yang terisolasi.

6. **Modul 6: Analisis Kompleksitas & Benchmark Runtime**
   * Menampilkan tabel perbandingan kompleksitas waktu (*Best, Average, Worst Case*) dan kompleksitas ruang (*Space Complexity*) dalam notasi Big-O.
   * Melakukan uji kinerja empiris (*runtime benchmark* dalam milidetik) dengan menyimulasikan dataset sebanyak $N = 100$ paket.

---

## 🗺️ Peta Zona Gudang (Topologi Graf)

Sistem memodelkan tata letak gudang ke dalam 7 simpul (*node*) zona utama:

* **Zona A**: Dock Penerimaan (*Inbound Gate*)
* **Zona B**: Zona Sortir Cepat / RETUR
* **Zona C**: Rak Aisle 1 (Barang Elektronik / `R-1xx`)
* **Zona D**: Rak Aisle 2 (Barang Fashion & Pangan / `R-2xx`)
* **Zona E**: Zona Cold Storage (Kosmetik & Kesehatan / `R-3xx`)
* **Zona F**: Area Pengepakan (*Packing Station*)
* **Zona G**: Dock Pengiriman (*Outbound Gate*)

---

## 📊 Ringkasan Kompleksitas Algoritma

| Algoritma / Struktur Data | Best Case | Average Case | Worst Case | Space Complexity |
| :--- | :---: | :---: | :---: | :---: |
| **Custom Hash Table (Search)** | $O(1)$ | $O(1 + \alpha)$ | $O(N)$ | $O(N + M)$ |
| **Bubble Sort (Berat)** | $O(N)$ | $O(N^2)$ | $O(N^2)$ | $O(1)$ |
| **Selection Sort (Expired)** | $O(N^2)$ | $O(N^2)$ | $O(N^2)$ | $O(1)$ |
| **Quick Sort (Resi ID)** | $O(N \log N)$ | $O(N \log N)$ | $O(N^2)$ | $O(\log N)$ |
| **Linear Search (Nama)** | $O(1)$ | $O(N)$ | $O(N)$ | $O(1)$ |
| **Binary Search (Resi ID)** | $O(1)$ | $O(\log N)$ | $O(\log N)$ | $O(1)$ |
| **BFS Shortest Path (Graph)** | $O(V + E)$ | $O(V + E)$ | $O(V + E)$ | $O(V)$ |
| **DFS Inspection Tour (Graph)**| $O(V + E)$ | $O(V + E)$ | $O(V + E)$ | $O(V)$ |

> *Keterangan: $N$ = jumlah paket, $M$ = ukuran bucket (13), $\alpha = N/M$ (load factor), $V$ = jumlah zona (7), $E$ = jumlah jalur penghubung (9).*

---

## 🚀 Cara Menjalankan Program

### Prasyarat
* **Python 3.10** atau versi yang lebih baru (menggunakan *type hinting* modern seperti `list[dict]` dan `X | Y`).
* Tidak memerlukan instalasi pustaka eksternal (100% menggunakan *Python Standard Library*: `collections`, `datetime`, `csv`, `os`, `random`, `re`, `time`).

### Langkah Eksekusi
1. Pastikan file `LogiRoute.py` berada di direktori kerja Anda.
2. Buka terminal atau *Command Prompt*, lalu arahkan ke direktori tersebut.
3. Jalankan perintah berikut:
   ```bash
   python LogiRoute.py
   ```
4. Saat pertama kali dijalankan, program akan otomatis membuat file **`data_paket_gudang.csv`** yang berisi 5 data paket sampel awal jika file tersebut belum tersedia.

---

## 📁 Struktur File

```text
├── LogiRoute.py             # Kode sumber utama aplikasi CLI LogiRoute Engine
├── data_paket_gudang.csv    # Database penyimpanan inventaris paket (dibuat otomatis)
└── README.md                # Dokumentasi proyek
```