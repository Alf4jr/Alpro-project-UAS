"""
LogiRoute Engine - SmartLogistics Hub (CLI Prototype)
Program Simulasi Manajemen Gudang Pintar berbasis Konsol (CLI)
Mengimplementasikan Struktur Data dan Algoritma (Hash Table, Sorting, Searching, dan Graph).
"""

from collections import deque
from datetime import datetime
import csv
import os
import random
import re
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

VALID_CATEGORIES = {
    "Elektronik",
    "Pangan",
    "Fashion",
    "Kosmetik",
    "Kesehatan",
    "Peralatan",
}

FOOD_AND_MEDICINE_CATEGORIES = {"pangan", "kesehatan"}

SAMPLE_PACKAGES = [
    {
        "resi_id": 10521,
        "kode_barang": "PKG-01",
        "nama_barang": "Mouse Wireless Ergonomic",
        "kategori": "Elektronik",
        "berat_kg": 0.30,
        "expired_date": "01/15/2027",
        "kondisi": "Baik",
        "rak_tujuan": "R-101",
    },
    {
        "resi_id": 10342,
        "kode_barang": "PKG-02",
        "nama_barang": "Kopi Arabika Kerinci 250g",
        "kategori": "Pangan",
        "berat_kg": 1.00,
        "expired_date": "06/30/2025",
        "kondisi": "Baik",
        "rak_tujuan": "R-204",
    },
    {
        "resi_id": 10984,
        "kode_barang": "PKG-03",
        "nama_barang": "Biskuit Gandum Kaleng",
        "kategori": "Pangan",
        "berat_kg": 0.50,
        "expired_date": "04/10/2025",
        "kondisi": "Baik",
        "rak_tujuan": "R-205",
    },
    {
        "resi_id": 10112,
        "kode_barang": "PKG-04",
        "nama_barang": "Monitor LED 24 Inch IPS",
        "kategori": "Elektronik",
        "berat_kg": 4.50,
        "expired_date": "12/01/2028",
        "kondisi": "Baik",
        "rak_tujuan": "R-102",
    },
    {
        "resi_id": 10763,
        "kode_barang": "PKG-05",
        "nama_barang": "Serum Vitamin C Wajah",
        "kategori": "Kosmetik",
        "berat_kg": 0.20,
        "expired_date": "11/20/2025",
        "kondisi": "Baik",
        "rak_tujuan": "R-301",
    },
]

WAREHOUSE_ZONES = {
    "A": "Dock Penerimaan (Inbound Gate)",
    "B": "Zona Sortir Cepat / RETUR",
    "C": "Rak Aisle 1 (Barang Elektronik / R-1xx)",
    "D": "Rak Aisle 2 (Barang Fashion & Pangan / R-2xx)",
    "E": "Zona Cold Storage (Penyimpanan Dingin & Obat / R-3xx)",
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

RACK_MAP = {
    "elektronik": ["R-101", "R-102", "R-103"],
    "pangan": ["R-201", "R-202"],
    "fashion": ["R-203", "R-204"],
    "kosmetik": ["R-301", "R-302"],
    "kesehatan": ["R-303", "R-304"],
    "peralatan": ["R-401", "R-402"],
}


class CustomHashTable:
    """Hash Table mandiri menggunakan teknik Separate Chaining."""

    def __init__(self, capacity: int = 13):
        self.capacity = capacity
        self.buckets = [[] for _ in range(capacity)]
        self.count = 0

    def hash_function(self, key) -> int:
        key_str = str(key).strip()
        match = re.search(r"(\d+)$", key_str)
        if match:
            num = int(match.group(1))
            return (num * 9 + 10) % self.capacity
        weighted_ascii = sum((i + 1) * ord(ch) for i, ch in enumerate(key_str))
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
        return next((val for k, val in self.buckets[idx] if k == key), None)

    def delete(self, key) -> bool:
        idx = self.hash_function(key)
        for i, (k, _) in enumerate(self.buckets[idx]):
            if k == key:
                del self.buckets[idx][i]
                self.count -= 1
                return True
        return False

    def display_table(self) -> None:
        line = "-" * 115
        print(f"\n{'Slot':<5}{'Isi':<5}Rantai (kode_barang)")
        print(line)
        used_slots = 0
        collisions = 0
        for i, bucket in enumerate(self.buckets):
            isi = len(bucket)
            if isi > 0:
                used_slots += 1
                collisions += isi - 1
            rantai = " -> ".join(str(item[0]) for item in bucket)
            print(f"{i:<5}{isi:<5}{rantai}")
        print(line)
        load_factor = self.count / self.capacity if self.capacity else 0.0
        print(
            f"Total item: {self.count} | Slot terpakai: {used_slots}/{self.capacity} | "
            f"Jumlah tabrakan: {collisions} | Load factor: {load_factor:.2f}"
        )


def is_valid_date(date_str: str) -> bool:
    exp = date_str.strip()
    if exp in {"-", "N/A", "na", "none", ""}:
        return True
    try:
        datetime.strptime(exp, "%m/%d/%Y")
        return True
    except ValueError:
        return False


def format_date_mdy(date_str: str) -> str:
    exp = str(date_str).strip()
    if exp in {"-", "N/A", "na", "none", ""}:
        return "-"
    try:
        return datetime.strptime(exp, "%m/%d/%Y").strftime("%m/%d/%Y")
    except ValueError:
        return exp


def parse_expired_sort_key(date_str: str) -> datetime | None:
    exp = str(date_str).strip()
    if exp in {"-", "N/A", "na", "none", ""}:
        return None
    try:
        return datetime.strptime(exp, "%m/%d/%Y")
    except ValueError:
        return None


def generate_next_kode_barang(
    inventory: list[dict], default_prefix: str = "PKG", width: int = 2
) -> str:
    max_num = 0
    prefix = default_prefix
    pattern = re.compile(r"^([A-Za-z]+)-(\d+)$")
    for item in inventory:
        match = pattern.match(str(item.get("kode_barang", "")).strip())
        if match:
            num_val = int(match.group(2))
            if num_val >= max_num:
                max_num = num_val
                prefix = match.group(1)
    return f"{prefix}-{max_num + 1:0{width}d}"


def map_rack_by_category(kategori: str, slot_idx: int) -> str:
    kat = kategori.strip().lower()
    racks = next(
        (v for k, v in RACK_MAP.items() if k in kat),
        ["R-101", "R-201", "R-301", "R-401"],
    )
    return racks[slot_idx % len(racks)]


def resolve_goal_zone(goal_input: str, inventory: list[dict]) -> str | None:
    raw = goal_input.strip().upper()
    if not raw:
        return None
    if raw in WAREHOUSE_ZONES:
        return raw
    if raw == "RETUR":
        return "B"

    rack_match = re.match(r"^R-(\d)(\d{2})$", raw)
    if rack_match:
        return {"1": "C", "2": "D", "3": "E"}.get(rack_match.group(1))

    for item in inventory:
        if str(item.get("rak_tujuan", "")).strip().upper() == raw:
            kat = str(item.get("kategori", "")).strip().lower()
            if "elektronik" in kat:
                return "C"
            if "pangan" in kat or "fashion" in kat:
                return "D"
            if "kosmetik" in kat or "kesehatan" in kat:
                return "E"
    return None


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
                    "expired_date": format_date_mdy(item["expired_date"]),
                    "kondisi": str(item["kondisi"]).strip(),
                    "rak_tujuan": str(item["rak_tujuan"]).strip(),
                }
            )


def load_csv_if_exists(csv_path: str) -> list[dict] | None:
    if not os.path.exists(csv_path):
        return None
    loaded = []
    with open(csv_path, mode="r", encoding="utf-8-sig") as f:
        for row_num, row in enumerate(csv.DictReader(f), start=2):
            try:
                loaded.append(
                    {
                        "resi_id": int(row["resi_id"].strip()),
                        "kode_barang": row["kode_barang"].strip(),
                        "nama_barang": row["nama_barang"].strip(),
                        "kategori": row["kategori"].strip(),
                        "berat_kg": float(row["berat_kg"].strip()),
                        "expired_date": format_date_mdy(row["expired_date"]),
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

    kode_bersih = kode_barang.strip() or generate_next_kode_barang(inventory)
    if not nama_barang.strip():
        print("[GAGAL] Validasi gagal: nama_barang tidak boleh kosong.")
        return None

    if kode_bersih.lower() in {str(i["kode_barang"]).strip().lower() for i in inventory}:
        print(f"[GAGAL] Validasi gagal: kode_barang '{kode_bersih}' sudah terdaftar.")
        return None

    if berat_kg <= 0:
        print("[GAGAL] Validasi gagal: berat_kg harus lebih besar dari 0.")
        return None

    if not is_valid_date(expired_date):
        print(
            "[GAGAL] Validasi gagal: expired_date harus berformat MM/DD/YYYY (atau '-' jika tidak ada)."
        )
        return None

    resi_id = generate_unique_resi({item["resi_id"] for item in inventory})
    slot_idx = hash_table.hash_function(kode_bersih)
    rak_tujuan = map_rack_by_category(kategori, slot_idx)

    paket = {
        "resi_id": resi_id,
        "kode_barang": kode_bersih,
        "nama_barang": nama_barang.strip(),
        "kategori": kategori.strip(),
        "berat_kg": float(berat_kg),
        "expired_date": format_date_mdy(expired_date),
        "kondisi": "Baik",
        "rak_tujuan": rak_tujuan,
    }

    inventory.append(paket)
    hash_table.insert(kode_bersih, paket)
    save_to_csv(csv_path, inventory)

    print("\n=== LABEL RESI BERHASIL DICETAK ===")
    for label, val in [
        ("Resi ID", paket["resi_id"]),
        ("Kode Barang", paket["kode_barang"]),
        ("Nama Barang", paket["nama_barang"]),
        ("Kategori", paket["kategori"]),
        ("Berat (kg)", f"{paket['berat_kg']:.2f}"),
        ("Expired Date", paket["expired_date"]),
        ("Kondisi", paket["kondisi"]),
        ("Rak Tujuan", f"{paket['rak_tujuan']} (Hash Slot: {slot_idx})"),
        ("Tersimpan ke", csv_path),
    ]:
        print(f"{label:<13}: {val}")
    return paket


def bubble_sort_berat(items: list[dict]) -> list[dict]:
    """
    3.1 Bubble Sort:
    Mengurutkan paket di area transit berdasarkan berat_kg dari paling ringan
    ke terberat dengan menukar elemen bertetangga secara berulang.
    """
    arr = [dict(item) for item in items]
    n = len(arr)
    for i in range(n - 1):
        swapped = False
        for j in range(0, n - i - 1):
            if float(arr[j]["berat_kg"]) > float(arr[j + 1]["berat_kg"]):
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
        if not swapped:
            break
    return arr


def selection_sort_expired(items: list[dict]) -> list[dict]:
    """
    3.2 Selection Sort:
    Mengurutkan paket makanan/obat (Pangan & Kesehatan) berdasarkan
    expired_date terdekat (FIFO/FEFO) dengan memilih elemen terkecil per pass.
    """
    filtered = [
        dict(item)
        for item in items
        if str(item.get("kategori", "")).strip().lower() in FOOD_AND_MEDICINE_CATEGORIES
        and parse_expired_sort_key(item.get("expired_date", "")) is not None
    ]
    n = len(filtered)
    for i in range(n):
        min_idx = i
        min_date = parse_expired_sort_key(filtered[min_idx]["expired_date"])
        for j in range(i + 1, n):
            curr_date = parse_expired_sort_key(filtered[j]["expired_date"])
            if curr_date is not None and (min_date is None or curr_date < min_date):
                min_idx = j
                min_date = curr_date
        if min_idx != i:
            filtered[i], filtered[min_idx] = filtered[min_idx], filtered[i]
    return filtered


def quicksort_resi(items: list[dict]) -> list[dict]:
    """
    3.3 Quick Sort Rekursif (Divide and Conquer):
    Mengurutkan data inventaris berdasarkan resi_id (integer) dari kecil ke besar.
    """
    if len(items) <= 1:
        return [dict(item) for item in items]
    pivot = int(items[len(items) // 2]["resi_id"])
    left = [dict(i) for i in items if int(i["resi_id"]) < pivot]
    middle = [dict(i) for i in items if int(i["resi_id"]) == pivot]
    right = [dict(i) for i in items if int(i["resi_id"]) > pivot]
    return quicksort_resi(left) + middle + quicksort_resi(right)


def linear_search_nama(items: list[dict], keyword: str) -> list[dict]:
    query = keyword.strip().lower()
    return [item for item in items if query in item["nama_barang"].lower()]


def binary_search_resi(
    items: list[dict], target_resi: int, is_sorted_by_resi: bool
) -> tuple[dict | None, list[dict]]:
    if not is_sorted_by_resi:
        print(
            "[VALIDASI] Status is_sorted_by_resi = False. Mengurutkan data dengan Quick Sort terlebih dahulu..."
        )
        sorted_items = quicksort_resi(items)
    else:
        sorted_items = items

    low, high = 0, len(sorted_items) - 1
    while low <= high:
        mid = (low + high) // 2
        mid_val = int(sorted_items[mid]["resi_id"])
        if mid_val == target_resi:
            return sorted_items[mid], sorted_items
        if mid_val < target_resi:
            low = mid + 1
        else:
            high = mid - 1
    return None, sorted_items


def bfs_shortest_path(
    graph: dict[str, list[str]], start: str, goal: str
) -> tuple[list[str], int]:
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


def dfs_inspection_tour(
    graph: dict[str, list[str]], start: str
) -> tuple[list[str], list[str]]:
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


def print_complexity_table() -> None:
    print("\n=== TABEL ANALISIS KOMPLEKSITAS BIG-O TEORETIS ===")
    header = f"{'Algoritma / Struktur':<26} | {'Best Case':<10} | {'Average Case':<12} | {'Worst Case':<12} | {'Space':<8}"
    rows = [
        ("Custom Hash Table (Search)", "O(1)", "O(1 + α)", "O(N)", "O(N + M)"),
        ("Bubble Sort (Berat)", "O(N)", "O(N^2)", "O(N^2)", "O(1)"),
        ("Selection Sort (Expired)", "O(N^2)", "O(N^2)", "O(N^2)", "O(1)"),
        ("Quick Sort (Resi ID)", "O(N log N)", "O(N log N)", "O(N^2)", "O(log N)"),
        ("Linear Search (Nama)", "O(1)", "O(N)", "O(N)", "O(1)"),
        ("Binary Search (Resi ID)", "O(1)", "O(log N)", "O(log N)", "O(1)"),
        ("BFS Shortest Path (Graph)", "O(V + E)", "O(V + E)", "O(V + E)", "O(V)"),
        ("DFS Inspection Tour (Graph)", "O(V + E)", "O(V + E)", "O(V + E)", "O(V)"),
    ]
    print("-" * len(header))
    print(header)
    print("-" * len(header))
    for r in rows:
        print(f"{r[0]:<26} | {r[1]:<10} | {r[2]:<12} | {r[3]:<12} | {r[4]:<8}")
    print("-" * len(header))
    print("Keterangan: N = jumlah paket, M = ukuran bucket (13), α = N/M, V = simpul (7), E = sisi.")


def _measure_ms(func, *args) -> float:
    t0 = time.perf_counter()
    func(*args)
    return (time.perf_counter() - t0) * 1000


def run_benchmark(inventory: list[dict]) -> None:
    print_complexity_table()
    base_data = inventory or SAMPLE_PACKAGES
    print(f"\n=== UJI KINERJA EMPIRIS RUNTIME (N = 100 | Sumber: {CSV_FILE_PATH}) ===")

    dataset = []
    for i in range(100):
        if i < len(base_data):
            dataset.append(dict(base_data[i]))
        else:
            src = base_data[i % len(base_data)]
            dataset.append(
                {
                    **src,
                    "resi_id": 10000 + ((i * 37) % 89999),
                    "berat_kg": round(((i * 13) % 500) / 100 + 0.1, 2),
                }
            )

    t_bubble = _measure_ms(bubble_sort_berat, dataset)
    t_selection = _measure_ms(selection_sort_expired, dataset)
    t_quick = _measure_ms(quicksort_resi, dataset)
    sorted_q = quicksort_resi(dataset)
    t_bin = _measure_ms(binary_search_resi, sorted_q, sorted_q[-1]["resi_id"], True)

    print(
        f"N= 100 | Bubble: {t_bubble:6.2f} ms | Selection: {t_selection:6.2f} ms | "
        f"QuickSort: {t_quick:6.2f} ms | BinarySearch: {t_bin:6.4f} ms"
    )


def rebuild_hash_from_inventory(inventory: list[dict], capacity: int = 13) -> CustomHashTable:
    ht = CustomHashTable(capacity=capacity)
    for item in inventory:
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
            f"Kategori: {p['kategori']} | Berat: {p['berat_kg']:.2f} kg | "
            f"Exp: {format_date_mdy(p['expired_date'])} | Rak: {p['rak_tujuan']}"
        )


def print_main_menu() -> None:
    border = "=" * 78
    menu_items = [
        "1. Registrasi Paket Baru (Modul 1: Validasi & Intake)",
        "2. Tampilkan Status Custom Hash Table (Modul 2: Bucket & Kolisi)",
        "3. Menu Sorting Inventaris (Modul 3: Bubble, Selection, Quick)",
        "4. Menu Pencarian Paket (Modul 4: Linear & Binary Search)",
        "5. Navigasi Jalur Terpendek AGV - BFS (Modul 5: Rute Optimal)",
        "6. Tur Patroli Inspeksi Lorong - DFS (Modul 5: Penelusuran Penuh)",
        "7. Jalankan Uji Kinerja Empiris Runtime (Modul 6: Benchmark)",
        "8. Muat Data Sampel CSV / Reset Data",
        "0. Keluar dari Sistem",
    ]
    print(f"\n{border}\n               LOGIROUTE ENGINE - SMARTLOGISTICS HUB v1.0\n{border}")
    for line in menu_items:
        print(line)
    print(border)


def load_inventory_source(csv_path: str, announce_prefix: str = "INFO") -> list[dict]:
    loaded = load_csv_if_exists(csv_path)
    if loaded is not None:
        print(f"[{announce_prefix}] Memuat {len(loaded)} data asli dari '{csv_path}'.")
        return loaded
    data = [dict(x) for x in SAMPLE_PACKAGES]
    save_to_csv(csv_path, data)
    print(f"[INFO] '{csv_path}' belum ada; dibuat otomatis dari data sampel.")
    return data


def main() -> None:
    inventory = load_inventory_source(CSV_FILE_PATH, "INFO")
    hash_table = rebuild_hash_from_inventory(inventory, capacity=13)
    is_sorted_by_resi = False

    while True:
        print_main_menu()
        choice = input("Pilih Menu [0-8]: ").strip()

        if choice == "1":
            kondisi = input("Kondisi fisik (Baik/Rusak): ").strip()
            if kondisi.lower() != "baik":
                registrasi_paket(inventory, hash_table, kondisi, "", "", "", 0.0, "")
                continue

            next_kode = generate_next_kode_barang(inventory, default_prefix="PKG", width=2)
            kode_input = input(f"Kode Barang ({next_kode}): ").strip()
            kode = kode_input or next_kode

            nama = input("Nama Barang: ").strip()
            print("Pilihan Kategori:")
            for cat in sorted(VALID_CATEGORIES):
                print(f" - {cat}")
            kategori_input = input("Masukkan Kategori: ").strip()
            matched_cat = next(
                (c for c in VALID_CATEGORIES if c.lower() == kategori_input.lower()), None
            )
            if not matched_cat:
                print(f"[GAGAL] Kategori '{kategori_input}' tidak valid.")
                continue

            try:
                berat = float(input("Berat (kg): ").strip())
            except ValueError:
                print("[GAGAL] Berat harus berupa angka.")
                continue

            exp_date = (
                input("Expired Date (format MM/DD/YYYY, atau '-' jika tidak ada): ").strip()
                or "-"
            )
            if registrasi_paket(
                inventory, hash_table, kondisi, kode, nama, matched_cat, berat, exp_date, CSV_FILE_PATH
            ):
                is_sorted_by_resi = False

        elif choice == "2":
            hash_table.display_table()

        elif choice == "3":
            print(
                "a. Bubble Sort (Berat Paket - Ringan ke Terberat)\n"
                "b. Selection Sort (Expired Date Terdekat - Paket Pangan & Kesehatan)\n"
                "c. Quick Sort Rekursif (Tracking / Resi ID - Kecil ke Besar)"
            )
            sub = input("Pilih metode [a/b/c]: ").strip().lower()
            if sub == "a":
                print_packages(
                    "HASIL BUBBLE SORT (BERAT TERINGAN -> TERBERAT)",
                    bubble_sort_berat(inventory),
                )
            elif sub == "b":
                print_packages(
                    "HASIL SELECTION SORT (EXPIRED TERDEKAT - PANGAN & KESEHATAN)",
                    selection_sort_expired(inventory),
                )
            elif sub == "c":
                inventory = quicksort_resi(inventory)
                is_sorted_by_resi = True
                print_packages("HASIL QUICK SORT REKURSIF (RESI ID)", inventory)
            else:
                print("Pilihan sorting tidak valid.")

        elif choice == "4":
            print("a. Linear Search (Nama Barang)\nb. Binary Search (Resi ID)")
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
                found, inventory = binary_search_resi(inventory, target_resi, is_sorted_by_resi)
                is_sorted_by_resi = True
                if found:
                    print_packages("PAKET DITEMUKAN (BINARY SEARCH)", [found])
                else:
                    print(f"Paket dengan Resi ID {target_resi} tidak ditemukan.")
            else:
                print("Pilihan pencarian tidak valid.")

        elif choice == "5":
            print("\nDaftar Zona Gudang:")
            for kode_z, deskripsi in WAREHOUSE_ZONES.items():
                print(f"  {kode_z}: {deskripsi}")
            goal_raw = input("Masukkan Zona Tujuan (C/D/E/F/G) atau Nomor Rak (misal R-301): ").strip()
            goal_node = resolve_goal_zone(goal_raw, inventory)
            if not goal_node:
                print("Zona tujuan atau nomor rak tidak valid.")
                continue
            path, hops = bfs_shortest_path(WAREHOUSE_GRAPH, "A", goal_node)
            print(
                f"Rute Terpendek (BFS): {' -> '.join(path)} ({hops} hop)"
                if path
                else "Jalur tidak ditemukan atau simpul tidak valid."
            )

        elif choice == "6":
            order, isolated = dfs_inspection_tour(WAREHOUSE_GRAPH, "A")
            print(f"\nUrutan Patroli DFS dari Zona A: {' -> '.join(order)}")
            if not isolated:
                print(
                    f"Status Graf: Seluruh {len(WAREHOUSE_GRAPH)} zona gudang terhubung (tidak ada zona terisolasi)."
                )
            else:
                print(f"Status Graf: Zona terisolasi terdeteksi: {', '.join(isolated)}")

        elif choice == "7":
            run_benchmark(inventory)

        elif choice == "8":
            inventory = load_inventory_source(CSV_FILE_PATH, "SUKSES")
            hash_table = rebuild_hash_from_inventory(inventory, capacity=13)
            is_sorted_by_resi = False

        elif choice == "0":
            print("Keluar dari LogiRoute Engine. Sampai jumpa!")
            break

        else:
            print("Pilihan menu tidak valid. Silakan pilih 0-8.")


if __name__ == "__main__":
    main()