"""Modul khusus seluruh perhitungan Algoritma Greedy untuk 0/1 Integer Knapsack."""

from time import perf_counter

## Daftar konstanta nama metode Greedy yang tersedia di aplikasi
METODE_GREEDY = (
    "Greedy by Density",
    "Greedy by Profit",
    "Greedy by Weight",
)


## Langkah 1: Fungsi menghitung rasio Density (Profit dibagi Berat)
def hitung_density(berat: int | float, profit: int | float) -> float:
    """Menghitung rasio profit/berat secara aman terhadap pembagian nol."""
    ## Cegah error pembagian nol apabila ada barang dengan berat = 0
    if berat == 0:
        return float("inf") if profit > 0 else 0.0
    ## Hitung rasio efisiensi nilai per satuan berat (p_i / w_i)
    return profit / berat


## Fungsi bantu untuk memformat tampilan angka density ke bentuk teks dua desimal
def format_density(nilai_density: float) -> str:
    """Memformat angka density untuk ditampilkan pada tabel antarmuka."""
    if nilai_density == float("inf"):
        return "∞ (Berat 0)"
    return f"{nilai_density:.2f}"


## Langkah 2: Menentukan aturan pengurutan (sorting key) berdasarkan jenis Greedy
def _kunci_urutan_greedy(metode: str):
    """Mengembalikan fungsi kunci pengurutan sesuai variasi metode Greedy."""
    ## Greedy by Profit: urutkan dari nilai/profit terbesar ke terkecil (-profit)
    if metode == "Greedy by Profit":
        return lambda item: -item[2]
    ## Greedy by Weight: urutkan dari berat paling ringan ke paling berat (+berat)
    if metode == "Greedy by Weight":
        return lambda item: item[1]
    ## Greedy by Density: urutkan dari rasio (profit / berat) terbesar ke terkecil
    if metode == "Greedy by Density":
        def urutan_density(item):
            _, berat, profit = item
            ## Barang berbobot 0 dan bernilai positif mendapat prioritas paling atas
            if berat == 0:
                return (0, -profit) if profit > 0 else (2, 0.0)
            return (1, -(profit / berat))

        return urutan_density
    raise ValueError(f"Metode Greedy tidak dikenali: {metode}")


## Langkah 3: Fungsi inti eksekusi algoritma Greedy 0/1 Knapsack langkah demi langkah
def langkah_greedy(barang: list[tuple[str, int, int]], kapasitas: int, metode: str = "Greedy by Density"):
    """
    Menjalankan algoritma Greedy 0/1 Knapsack sekaligus mencatat langkah-langkah prosesnya.
    Mengembalikan tuple (indeks_terpilih, daftar_langkah).
    """
    ## Tahap 3a: Ambil fungsi kunci pengurutan sesuai metode Greedy yang dipilih
    key = _kunci_urutan_greedy(metode)
    ## Tahap 3b: Urutkan indeks barang berdasarkan prioritas tertinggi lebih dulu
    urutan_indeks = sorted(range(len(barang)), key=lambda i: (key(barang[i]), i))

    ## Tahap 3c: Inisialisasi variabel penampung hasil, sisa kapasitas K, berat, dan profit
    terpilih = []
    langkah_proses = []
    sisa = kapasitas
    berat_kumulatif = 0
    profit_kumulatif = 0

    ## Tahap 3d: Periksa setiap barang satu per satu sesuai urutan prioritas hasil sorting
    for nomor_langkah, indeks in enumerate(urutan_indeks, start=1):
        nama, berat, profit = barang[indeks]
        density = hitung_density(berat, profit)
        sisa_sebelum = sisa
        ## Uji kelayakan: cek apakah berat barang masih muat di sisa kapasitas K
        muat = berat <= sisa_sebelum

        if muat:
            ## Jika muat: masukkan barang ke keranjang, kurangi sisa K, dan tambahkan berat & profit
            terpilih.append(indeks)
            sisa -= berat
            berat_kumulatif += berat
            profit_kumulatif += profit
            keputusan = "Diambil"
        else:
            ## Jika tidak muat: lewati barang karena pada 0/1 Knapsack barang tidak boleh dipotong
            keputusan = "Dilewati (Tidak Muat)"

        ## Tahap 3e: Catat seluruh detail langkah ini untuk ditampilkan pada tabel & animasi
        langkah_proses.append(
            {
                "langkah": nomor_langkah,
                "indeks_awal": indeks,
                "nama": nama,
                "berat": berat,
                "profit": profit,
                "density": density,
                "sisa_sebelum": sisa_sebelum,
                "uji_kapasitas": f"{berat} <= {sisa_sebelum} ({'Ya' if muat else 'Tidak'})",
                "muat": muat,
                "keputusan": keputusan,
                "sisa_sesudah": sisa,
                "berat_kumulatif": berat_kumulatif,
                "profit_kumulatif": profit_kumulatif,
            }
        )

    ## Kembalikan daftar indeks barang terpilih beserta riwayat lengkap tiap langkahnya
    return terpilih, langkah_proses


## Fungsi pemanggil singkat variasi 1: Greedy by Profit
def greedy_by_profit(barang: list[tuple[str, int, int]], kapasitas: int) -> list[int]:
    """Memilih barang feasible menurut profit terbesar terlebih dahulu."""
    terpilih, _ = langkah_greedy(barang, kapasitas, "Greedy by Profit")
    return terpilih


## Fungsi pemanggil singkat variasi 2: Greedy by Density
def greedy_by_density(barang: list[tuple[str, int, int]], kapasitas: int) -> list[int]:
    """Memilih barang feasible menurut rasio profit/berat terbesar terlebih dahulu."""
    terpilih, _ = langkah_greedy(barang, kapasitas, "Greedy by Density")
    return terpilih


## Fungsi pemanggil singkat variasi 3: Greedy by Weight
def greedy_by_weight(barang: list[tuple[str, int, int]], kapasitas: int) -> list[int]:
    """Memilih barang feasible menurut berat paling ringan terlebih dahulu."""
    terpilih, _ = langkah_greedy(barang, kapasitas, "Greedy by Weight")
    return terpilih


## Langkah 4: Membungkus hasil perhitungan Greedy beserta pengukuran waktu eksekusi (ms)
def hitung_ringkasan_greedy(
    nama_metode: str,
    barang: list[tuple[str, int, int]],
    kapasitas_tas: int,
) -> dict:
    """Menjalankan satu metode Greedy dan merangkum hasil, langkah, serta durasi eksekusinya."""
    ## Mulai pencatatan waktu eksekusi algoritma
    mulai = perf_counter()
    indeks_pilihan, langkah_proses = langkah_greedy(barang, kapasitas_tas, nama_metode)
    durasi_ms = (perf_counter() - mulai) * 1000

    ## Hitung total berat dan total profit dari seluruh barang yang berhasil diambil
    berat_total = sum(barang[i][1] for i in indeks_pilihan)
    profit_total = sum(barang[i][2] for i in indeks_pilihan)

    ## Kembalikan dictionary ringkasan lengkap ke antarmuka utama (UI)
    return {
        "metode": nama_metode,
        "barang": barang,
        "kapasitas": kapasitas_tas,
        "terpilih": indeks_pilihan,
        "berat": berat_total,
        "profit": profit_total,
        "sisa": kapasitas_tas - berat_total,
        "waktu_ms": durasi_ms,
        "dp": None,
        "jejak_dp": None,
        "langkah_greedy": langkah_proses,
    }
