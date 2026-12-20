"""Modul khusus seluruh perhitungan Algoritma Greedy untuk 0/1 Integer Knapsack."""

from time import perf_counter

METODE_GREEDY = (
    "Greedy by Density",
    "Greedy by Profit",
    "Greedy by Weight",
)


def hitung_density(berat: int | float, profit: int | float) -> float:
    """Menghitung rasio profit/berat secara aman terhadap pembagian nol."""
    if berat == 0:
        return float("inf") if profit > 0 else 0.0
    return profit / berat


def format_density(nilai_density: float) -> str:
    """Memformat angka density untuk ditampilkan pada tabel antarmuka."""
    if nilai_density == float("inf"):
        return "∞ (Berat 0)"
    return f"{nilai_density:.2f}"


def _kunci_urutan_greedy(metode: str):
    """Mengembalikan fungsi kunci pengurutan sesuai variasi metode Greedy."""
    if metode == "Greedy by Profit":
        return lambda item: -item[2]
    if metode == "Greedy by Weight":
        return lambda item: item[1]
    if metode == "Greedy by Density":
        def urutan_density(item):
            _, berat, profit = item
            if berat == 0:
                return (0, -profit) if profit > 0 else (2, 0.0)
            return (1, -(profit / berat))

        return urutan_density
    raise ValueError(f"Metode Greedy tidak dikenali: {metode}")


def langkah_greedy(barang: list[tuple[str, int, int]], kapasitas: int, metode: str = "Greedy by Density"):
    """
    Menjalankan algoritma Greedy 0/1 Knapsack sekaligus mencatat langkah-langkah prosesnya.
    Mengembalikan tuple (indeks_terpilih, daftar_langkah).
    """
    key = _kunci_urutan_greedy(metode)
    urutan_indeks = sorted(range(len(barang)), key=lambda i: (key(barang[i]), i))

    terpilih = []
    langkah_proses = []
    sisa = kapasitas
    berat_kumulatif = 0
    profit_kumulatif = 0

    for nomor_langkah, indeks in enumerate(urutan_indeks, start=1):
        nama, berat, profit = barang[indeks]
        density = hitung_density(berat, profit)
        sisa_sebelum = sisa
        muat = berat <= sisa_sebelum

        if muat:
            terpilih.append(indeks)
            sisa -= berat
            berat_kumulatif += berat
            profit_kumulatif += profit
            keputusan = "Diambil"
        else:
            keputusan = "Dilewati (Tidak Muat)"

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

    return terpilih, langkah_proses


def greedy_by_profit(barang: list[tuple[str, int, int]], kapasitas: int) -> list[int]:
    """Memilih barang feasible menurut profit terbesar terlebih dahulu."""
    terpilih, _ = langkah_greedy(barang, kapasitas, "Greedy by Profit")
    return terpilih


def greedy_by_density(barang: list[tuple[str, int, int]], kapasitas: int) -> list[int]:
    """Memilih barang feasible menurut rasio profit/berat terbesar terlebih dahulu."""
    terpilih, _ = langkah_greedy(barang, kapasitas, "Greedy by Density")
    return terpilih


def greedy_by_weight(barang: list[tuple[str, int, int]], kapasitas: int) -> list[int]:
    """Memilih barang feasible menurut berat paling ringan terlebih dahulu."""
    terpilih, _ = langkah_greedy(barang, kapasitas, "Greedy by Weight")
    return terpilih


def hitung_ringkasan_greedy(
    nama_metode: str,
    barang: list[tuple[str, int, int]],
    kapasitas_tas: int,
) -> dict:
    """Menjalankan satu metode Greedy dan merangkum hasil, langkah, serta durasi eksekusinya."""
    mulai = perf_counter()
    indeks_pilihan, langkah_proses = langkah_greedy(barang, kapasitas_tas, nama_metode)
    durasi_ms = (perf_counter() - mulai) * 1000

    berat_total = sum(barang[i][1] for i in indeks_pilihan)
    profit_total = sum(barang[i][2] for i in indeks_pilihan)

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
