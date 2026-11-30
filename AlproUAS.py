"""
LogiRoute Engine - SmartLogistics Hub (CLI Prototype)
Mata Kuliah: Algoritma dan Pemrograman (INF102)
"""

from collections import deque
from datetime import datetime
import csv
import os
import random
import time


CSV_FILE_PATH = "data_paket_gudang.csv"
CSV_FIELDNAMES = [
    "resi_id",
    "kode_barang",
    "nama_barang",
    "kategori",
    "berat_kg",
    "expired_date",
    "kondisi",
    "rak_tujuan",
]

SAMPLE_PACKAGES = [
    {
        "resi_id": 10521,
        "kode_barang": "PKG-01",
        "nama_barang": "Mouse Wireless Ergonomic",
        "kategori": "Elektronik",
        "berat_kg": 0.30,
        "expired_date": "2027-01-15",
        "kondisi": "Baik",
        "rak_tujuan": "R-101",
    },
    {
        "resi_id": 10342,
        "kode_barang": "PKG-02",
        "nama_barang": "Kopi Arabika Kerinci 250g",
        "kategori": "Pangan",
        "berat_kg": 1.00,
        "expired_date": "2025-06-30",
        "kondisi": "Baik",
        "rak_tujuan": "R-204",
    },
    {
        "resi_id": 10984,
        "kode_barang": "PKG-03",
        "nama_barang": "Biskuit Gandum Kaleng",
        "kategori": "Pangan",
        "berat_kg": 0.50,
        "expired_date": "2025-04-10",
        "kondisi": "Baik",
        "rak_tujuan": "R-205",
    },
    {
        "resi_id": 10112,
        "kode_barang": "PKG-04",
        "nama_barang": "Monitor LED 24 Inch IPS",
        "kategori": "Elektronik",
        "berat_kg": 4.50,
        "expired_date": "2028-12-01",
        "kondisi": "Baik",
        "rak_tujuan": "R-102",
    },
    {
        "resi_id": 10763,
        "kode_barang": "PKG-05",
        "nama_barang": "Serum Vitamin C Wajah",
        "kategori": "Obat/Perawatan",
        "berat_kg": 0.20,
        "expired_date": "2025-11-20",
        "kondisi": "Baik",
        "rak_tujuan": "R-301",
    },
]

WAREHOUSE_ZONES = {
    "A": "Dock Penerimaan (Inbound Gate)",
    "B": "Zona Sortir Cepat",
    "C": "Rak Aisle 1 (Barang Elektronik)",
    "D": "Rak Aisle 2 (Barang Fashion)",
    "E": "Zona Cold Storage (Penyimpanan Dingin)",
    "F": "Area Pengepakan (Packing Station)",
    "G": "Dock Pengiriman (Outbound Gate)",
}

WAREHOUSE_GRAPH = {
    "A": ["B", "C"],
    "B": ["A", "C", "D", "E"],
    "C": ["A", "B", "D"],
    "D": ["B", "C", "F"],
    "E": ["B", "F"],
    "F": ["D", "E", "G"],
    "G": ["F"],
}


class CustomHashTable:
    """Hash table mandiri dengan Separate Chaining dan ukuran prima M=11."""

    def __init__(self, capacity: int = 11):
        self.capacity = capacity
        self.buckets = [[] for _ in range(self.capacity)]
        self.count = 0

    def hash_function(self, key) -> int:
        key_str = str(key)
        weighted_ascii = sum((idx + 1) * ord(ch) for idx, ch in enumerate(key_str))
        return weighted_ascii % self.capacity

    def insert(self, key, data_paket: dict) -> int:
        idx = self.hash_function(key)
        for pair in self.buckets[idx]:
            if pair[0] == key:
                pair[1] = data_paket
                return idx
        self.buckets[idx].append([key, data_paket])
        self.count += 1
        return idx

    def search(self, key):
        idx = self.hash_function(key)
        for k, val in self.buckets[idx]:
            if k == key:
                return val
        return None

    def delete(self, key) -> bool:
        idx = self.hash_function(key)
        for i, (k, _) in enumerate(self.buckets[idx]):
            if k == key:
                del self.buckets[idx][i]
                self.count -= 1
                return True
        return False

    def display_table(self) -> None:
        print(f"\n--- CUSTOM HASH TABLE (M={self.capacity}, Total Entri={self.count}) ---")
        for i, bucket in enumerate(self.buckets):
            keys = [str(item[0]) for item in bucket]
            status = " [COLLISION]" if len(bucket) > 1 else ""
            isi = " -> ".join(keys) if keys else "(Kosong)"
            print(f"Slot [{i:02d}] ({len(bucket)}){status}: {isi}")


def is_valid_date(date_str: str) -> bool:
    try:
        datetime.strptime(date_str, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def map_rack_by_category(kategori: str, slot_idx: int) -> str:
    kat = kategori.strip().lower()
    if "elektronik" in kat:
        racks = ["R-101", "R-103", "R-104", "R-105"]
    elif "pangan" in kat or "fashion" in kat:
        racks = ["R-201", "R-202", "R-204", "R-205"]
    elif "dingin" in kat or "cold" in kat or "obat" in kat:
        racks = ["R-301", "R-302"]
    else:
        racks = ["R-101", "R-201", "R-301"]
    return racks[slot_idx % len(racks)]


def generate_unique_resi(existing_resis: set[int]) -> int:
    while True:
        resi = random.randint(10000, 99999)
        if resi not in existing_resis:
            return resi


def save_to_csv(csv_path: str, inventory: list[dict]) -> None:
    folder = os.path.dirname(csv_path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(csv_path, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CSV_FIELDNAMES)
        writer.writeheader()
        for item in inventory:
            writer.writerow(
                {
                    "resi_id": int(item["resi_id"]),
                    "kode_barang": str(item["kode_barang"]).strip(),
                    "nama_barang": str(item["nama_barang"]).strip(),
                    "kategori": str(item["kategori"]).strip(),
                    "berat_kg": f"{float(item['berat_kg']):.2f}",
                    "expired_date": str(item["expired_date"]).strip(),
                    "kondisi": str(item["kondisi"]).strip(),
                    "rak_tujuan": str(item["rak_tujuan"]).strip(),
                }
            )


def load_csv_if_exists(csv_path: str) -> list[dict] | None:
    if not os.path.exists(csv_path):
        return None
    loaded = []
    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row_num, row in enumerate(reader, start=2):
            try:
                loaded.append(
                    {
                        "resi_id": int(row["resi_id"].strip()),
                        "kode_barang": row["kode_barang"].strip(),
                        "nama_barang": row["nama_barang"].strip(),
                        "kategori": row["kategori"].strip(),
                        "berat_kg": float(row["berat_kg"].strip()),
                        "expired_date": row["expired_date"].strip(),
                        "kondisi": row["kondisi"].strip(),
                        "rak_tujuan": row["rak_tujuan"].strip(),
                    }
                )
            except (KeyError, ValueError, AttributeError) as exc:
                print(f"[PERINGATAN] Baris {row_num} di {csv_path} dilewati ({exc}).")
    return loaded


def registrasi_paket(
    inventory: list[dict],
    hash_table: CustomHashTable,
    kondisi: str,
    kode_barang: str,
    nama_barang: str,
    kategori: str,
    berat_kg: float,
    expired_date: str,
    csv_path: str = CSV_FILE_PATH,
) -> dict | None:
    if kondisi.strip().lower() != "baik":
        print("[DITOLAK] Paket berstatus 'Rusak' / tidak layak terima di dock.")
        return None

    if berat_kg <= 0:
        print("[GAGAL] Validasi gagal: berat_kg harus lebih besar dari 0.")
        return None

    if not is_valid_date(expired_date):
        print("[GAGAL] Validasi gagal: expired_date harus berformat YYYY-MM-DD.")
        return None

    existing_resis = {item["resi_id"] for item in inventory}
    resi_id = generate_unique_resi(existing_resis)
    slot_idx = hash_table.hash_function(kode_barang)
    rak_tujuan = map_rack_by_category(kategori, slot_idx)

    paket = {
        "resi_id": resi_id,
        "kode_barang": kode_barang.strip(),
        "nama_barang": nama_barang.strip(),
        "kategori": kategori.strip(),
        "berat_kg": float(berat_kg),
        "expired_date": expired_date.strip(),
        "kondisi": "Baik",
        "rak_tujuan": rak_tujuan,
    }

    inventory.append(paket)
    hash_table.insert(resi_id, paket)
    hash_table.insert(paket["kode_barang"], paket)
    save_to_csv(csv_path, inventory)

    print("\n=== LABEL RESI BERHASIL DICETAK ===")
    print(f"Resi ID      : {paket['resi_id']}")
    print(f"Kode Barang  : {paket['kode_barang']}")
    print(f"Nama Barang  : {paket['nama_barang']}")
    print(f"Kategori     : {paket['kategori']}")
    print(f"Berat (kg)   : {paket['berat_kg']:.2f}")
    print(f"Expired Date : {paket['expired_date']}")
    print(f"Kondisi      : {paket['kondisi']}")
    print(f"Rak Tujuan   : {paket['rak_tujuan']} (Hash Slot: {slot_idx})")
    print(f"Tersimpan ke : {csv_path}")
    return paket


def bubble_sort_berat(items: list[dict]) -> list[dict]:
    arr = [dict(item) for item in items]
    n = len(arr)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if arr[j]["berat_kg"] > arr[j + 1]["berat_kg"]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return arr


def selection_sort_expired(items: list[dict]) -> list[dict]:
    arr = [dict(item) for item in items]
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if arr[j]["expired_date"] < arr[min_idx]["expired_date"]:
                min_idx = j
        if min_idx != i:
            arr[i], arr[min_idx] = arr[min_idx], arr[i]
    return arr


def quicksort_resi(items: list[dict]) -> list[dict]:
    if len(items) <= 1:
        return [dict(item) for item in items]
    pivot = items[len(items) // 2]["resi_id"]
    left = [item for item in items if item["resi_id"] < pivot]
    middle = [item for item in items if item["resi_id"] == pivot]
    right = [item for item in items if item["resi_id"] > pivot]
    return quicksort_resi(left) + middle + quicksort_resi(right)


def linear_search_nama(items: list[dict], keyword: str) -> list[dict]:
    query = keyword.strip().lower()
    return [item for item in items if query in item["nama_barang"].lower()]


def binary_search_resi(items: list[dict], target_resi: int, is_sorted: bool) -> tuple[dict | None, list[dict]]:
    sorted_items = items if is_sorted else quicksort_resi(items)
    low, high = 0, len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        mid_val = sorted_items[mid]["resi_id"]
        if mid_val == target_resi:
            return sorted_items[mid], sorted_items
        if mid_val < target_resi:
            low = mid + 1
        else:
            high = mid - 1
    return None, sorted_items


def bfs_shortest_path(graph: dict[str, list[str]], start: str, goal: str) -> tuple[list[str], int]:
    start, goal = start.upper(), goal.upper()
    if start not in graph or goal not in graph:
        return [], -1
    if start == goal:
        return [start], 0

    queue = deque([start])
    visited = {start}
    parent = {start: None}

    while queue:
        current = queue.popleft()
        for neighbor in graph.get(current, []):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                if neighbor == goal:
                    path = []
                    node = goal
                    while node is not None:
                        path.append(node)
                        node = parent[node]
                    path.reverse()
                    return path, len(path) - 1
                queue.append(neighbor)

    return [], -1


def dfs_inspection_tour(graph: dict[str, list[str]], start: str) -> tuple[list[str], list[str]]:
    start = start.upper()
    visited_order: list[str] = []
    visited_set: set[str] = set()

    def _dfs(node: str) -> None:
        visited_set.add(node)
        visited_order.append(node)
        for neighbor in graph.get(node, []):
            if neighbor not in visited_set:
                _dfs(neighbor)

    if start in graph:
        _dfs(start)

    isolated = [node for node in graph if node not in visited_set]
    return visited_order, isolated


def rebuild_hash_from_inventory(inventory: list[dict], capacity: int = 11) -> CustomHashTable:
    ht = CustomHashTable(capacity=capacity)
    for item in inventory:
        ht.insert(item["resi_id"], item)
        ht.insert(item["kode_barang"], item)
    return ht


def print_packages(title: str, items: list[dict]) -> None:
    print(f"\n--- {title} ({len(items)} paket) ---")
    if not items:
        print("Tidak ada data paket.")
        return
    for p in items:
        print(
            f"Resi: {p['resi_id']} | Kode: {p['kode_barang']} | Nama: {p['nama_barang']} | "
            f"Berat: {p['berat_kg']:.2f} kg | Exp: {p['expired_date']} | Rak: {p['rak_tujuan']}"
        )


def run_benchmark(inventory: list[dict]) -> None:
    base_data = inventory if inventory else SAMPLE_PACKAGES
    print("\n--- UJI KINERJA EMPIRIS RUNTIME (MODUL 6) ---")
    for size in [100, 500, 1500]:
        dataset = []
        for i in range(size):
            src = base_data[i % len(base_data)]
            dataset.append(
                {
                    **src,
                    "resi_id": 10000 + ((i * 37) % 89999),
                    "berat_kg": round(((i * 13) % 500) / 100 + 0.1, 2),
                }
            )

        t0 = time.perf_counter()
        bubble_sort_berat(dataset)
        t_bubble = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        selection_sort_expired(dataset)
        t_selection = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        sorted_q = quicksort_resi(dataset)
        t_quick = (time.perf_counter() - t0) * 1000

        target = sorted_q[-1]["resi_id"]
        t0 = time.perf_counter()
        binary_search_resi(sorted_q, target, is_sorted=True)
        t_bin = (time.perf_counter() - t0) * 1000

        print(
            f"N={size:4d} | Bubble: {t_bubble:6.2f} ms | Selection: {t_selection:6.2f} ms | "
            f"QuickSort: {t_quick:6.2f} ms | BinarySearch: {t_bin:6.4f} ms"
        )


def main() -> None:
    loaded_initial = load_csv_if_exists(CSV_FILE_PATH)
    if loaded_initial is not None:
        inventory = loaded_initial
        print(f"[INFO] Memuat {len(inventory)} data dari '{CSV_FILE_PATH}'.")
    else:
        inventory = [dict(x) for x in SAMPLE_PACKAGES]
        save_to_csv(CSV_FILE_PATH, inventory)
        print(f"[INFO] '{CSV_FILE_PATH}' belum ada; dibuat otomatis dari data sampel.")

    hash_table = rebuild_hash_from_inventory(inventory, capacity=11)
    is_sorted_by_resi = False

    while True:
        print("\nLOGIROUTE ENGINE - SMARTLOGISTICS HUB v1.0")
        print("1. Registrasi Paket Baru (Modul 1: Validasi & Intake)")
        print("2. Tampilkan Status Custom Hash Table (Modul 2: Bucket & Kolisi)")
        print("3. Menu Sorting Inventaris (Modul 3: Bubble, Selection, Quick)")
        print("4. Menu Pencarian Paket (Modul 4: Linear & Binary Search)")
        print("5. Navigasi Jalur Terpendek AGV - BFS (Modul 5: Rute Optimal)")
        print("6. Tur Patroli Inspeksi Lorong - DFS (Modul 5: Penelusuran Penuh)")
        print("7. Jalankan Uji Kinerja Empiris Runtime (Modul 6: Benchmark)")
        print("8. Muat Ulang Data dari data_paket_gudang.csv")
        print("0. Keluar dari Sistem")

        choice = input("Pilih Menu [0-8]: ").strip()

        if choice == "1":
            kondisi = input("Kondisi fisik (Baik/Rusak): ").strip()
            if kondisi.lower() != "baik":
                registrasi_paket(inventory, hash_table, kondisi, "", "", "", 0.0, "")
                continue
            kode = input("Kode Barang (e.g. PKG-06): ").strip()
            nama = input("Nama Barang: ").strip()
            kategori = input("Kategori (Elektronik/Pangan/Fashion/Obat): ").strip()
            try:
                berat = float(input("Berat (kg): ").strip())
            except ValueError:
                print("[GAGAL] Berat harus berupa angka.")
                continue
            exp_date = input("Expired Date (YYYY-MM-DD): ").strip()
            created = registrasi_paket(
                inventory,
                hash_table,
                kondisi,
                kode,
                nama,
                kategori,
                berat,
                exp_date,
                csv_path=CSV_FILE_PATH,
            )
            if created:
                is_sorted_by_resi = False

        elif choice == "2":
            hash_table.display_table()

        elif choice == "3":
            print("a. Bubble Sort (Berat Paket)")
            print("b. Selection Sort (Expired Date / FIFO)")
            print("c. Quick Sort Rekursif (Tracking ID / Resi)")
            sub = input("Pilih metode [a/b/c]: ").strip().lower()
            if sub == "a":
                print_packages("HASIL BUBBLE SORT (BERAT TERINGAN -> TERBERAT)", bubble_sort_berat(inventory))
            elif sub == "b":
                print_packages("HASIL SELECTION SORT (EXPIRED TERDEKAT)", selection_sort_expired(inventory))
            elif sub == "c":
                inventory = quicksort_resi(inventory)
                is_sorted_by_resi = True
                print_packages("HASIL QUICK SORT (RESI ID)", inventory)
            else:
                print("Pilihan sorting tidak valid.")

        elif choice == "4":
            print("a. Linear Search (Nama Barang)")
            print("b. Binary Search (Tracking ID / Resi)")
            sub = input("Pilih pencarian [a/b]: ").strip().lower()
            if sub == "a":
                kw = input("Masukkan kata kunci nama barang: ").strip()
                print_packages(f"HASIL LINEAR SEARCH ('{kw}')", linear_search_nama(inventory, kw))
            elif sub == "b":
                try:
                    target_resi = int(input("Masukkan 5 digit Resi ID: ").strip())
                except ValueError:
                    print("Resi ID harus berupa bilangan bulat.")
                    continue
                if not is_sorted_by_resi:
                    print("[INFO] Data belum terurut menurut Resi ID. Menjalankan Quick Sort terlebih dahulu...")
                    inventory = quicksort_resi(inventory)
                    is_sorted_by_resi = True
                found, inventory = binary_search_resi(inventory, target_resi, is_sorted=True)
                if found:
                    print_packages("PAKET DITEMUKAN (BINARY SEARCH)", [found])
                else:
                    print(f"Paket dengan Resi ID {target_resi} tidak ditemukan.")
            else:
                print("Pilihan pencarian tidak valid.")

        elif choice == "5":
            print("Zona tersedia:", ", ".join(f"{k}={v}" for k, v in WAREHOUSE_ZONES.items()))
            start_node = input("Simpul awal (default A): ").strip().upper() or "A"
            goal_node = input("Simpul tujuan (e.g. E atau G): ").strip().upper()
            path, hops = bfs_shortest_path(WAREHOUSE_GRAPH, start_node, goal_node)
            if path:
                print(f"Lintasan terpendek: {' -> '.join(path)} | Jumlah lompatan (hop): {hops}")
            else:
                print("Jalur tidak ditemukan atau simpul tidak valid.")

        elif choice == "6":
            start_node = input("Simpul mulai patroli DFS (default A): ").strip().upper() or "A"
            order, isolated = dfs_inspection_tour(WAREHOUSE_GRAPH, start_node)
            print("Urutan kunjungan DFS:", " -> ".join(order))
            print("Zona terisolasi:", isolated if isolated else "Tidak ada (semua zona terhubung)")

        elif choice == "7":
            run_benchmark(inventory)

        elif choice == "8":
            loaded_csv = load_csv_if_exists(CSV_FILE_PATH)
            if loaded_csv is not None:
                inventory = loaded_csv
                print(f"[SUKSES] Memuat {len(inventory)} data dari '{CSV_FILE_PATH}'.")
            else:
                inventory = [dict(x) for x in SAMPLE_PACKAGES]
                save_to_csv(CSV_FILE_PATH, inventory)
                print(f"[INFO] '{CSV_FILE_PATH}' belum ada; dibuat ulang dari data sampel.")
            hash_table = rebuild_hash_from_inventory(inventory, capacity=11)
            is_sorted_by_resi = False

        elif choice == "0":
            print("Keluar dari LogiRoute Engine. Sampai jumpa!")
            break

        else:
            print("Pilihan menu tidak valid. Silakan pilih 0-8.")


if __name__ == "__main__":
    main()