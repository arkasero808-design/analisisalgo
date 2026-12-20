"""Modul khusus perhitungan Dynamic Programming 0/1 Integer Knapsack dan antarmuka CLI."""

from time import perf_counter


## Fungsi validasi pembacaan input bilangan bulat untuk mode terminal (CLI)
def baca_bilangan_bulat(pesan, minimum=None):
    """Membaca bilangan bulat dan mengulang pertanyaan jika input tidak valid."""
    while True:
        teks = input(pesan).strip()
        try:
            angka = int(teks)
        except ValueError:
            print("Input harus berupa bilangan bulat.")
            continue

        ## Pastikan angka tidak kurang dari batas minimum yang disyaratkan
        if minimum is not None and angka < minimum:
            print(f"Nilai harus paling sedikit {minimum}.")
            continue
        return angka


## Langkah 1: Fungsi utama Dynamic Programming (DP) untuk mencari solusi pasti optimal
def hitung_knapsack(barang, kapasitas):
    """Membangun tabel DP dan mengembalikan indeks barang terpilih serta tabelnya."""
    jumlah = len(barang)

    ## Tahap 1a: Inisialisasi tabel 2D dp berukuran (jumlah_barang + 1) x (kapasitas + 1) bernilai 0
    ## dp[i][c] menyimpan nilai maksimum dari i barang pertama pada kapasitas c
    dp = [[0] * (kapasitas + 1) for _ in range(jumlah + 1)]

    ## Tahap 1b: Pengisian tabel DP secara Bottom-Up dari barang ke-1 sampai ke-n
    for i in range(1, jumlah + 1):
        _, berat, nilai = barang[i - 1]
        for c in range(kapasitas + 1):
            ## Pilihan dasar: tidak mengambil barang ke-i (salin nilai baris di atasnya)
            dp[i][c] = dp[i - 1][c]

            ## Jika berat barang ke-i muat pada kapasitas c, bandingkan jika barang diambil
            if berat <= c:
                nilai_dengan_barang = dp[i - 1][c - berat] + nilai
                dp[i][c] = max(dp[i][c], nilai_dengan_barang)

    ## Tahap 1c: Penelusuran balik (Backtracking) dari pojok kanan bawah dp[jumlah][kapasitas]
    terpilih = []
    c = kapasitas
    for i in range(jumlah, 0, -1):
        ## Jika nilai dp[i][c] berbeda dari baris atasnya, berarti barang ke-i ikut diambil
        if dp[i][c] != dp[i - 1][c]:
            terpilih.append(i - 1)
            c -= barang[i - 1][1]

    ## Balik urutan agar kembali berurut sesuai indeks awal barang
    terpilih.reverse()
    return terpilih, dp


## Langkah 2: Mencatat rincian langkah penelusuran balik (backtracking) tabel DP untuk UI
def langkah_backtracking_dp(dp, barang, kapasitas):
    """Menghasilkan jejak langkah penelusuran balik (backtracking) pada tabel DP."""
    jejak = []
    c = kapasitas
    ## Telusuri mundur dari baris barang terakhir menuju baris barang pertama
    for i in range(len(barang), 0, -1):
        nama, berat, nilai = barang[i - 1]
        nilai_kini = dp[i][c]
        nilai_atas = dp[i - 1][c]
        ## Bandingkan sel saat ini dengan sel tepat di atasnya
        diambil = nilai_kini != nilai_atas
        c_sesudah = c - berat if diambil else c
        jejak.append(
            {
                "langkah": len(jejak) + 1,
                "baris_ke": i,
                "nama": nama,
                "berat": berat,
                "profit": nilai,
                "kapasitas_dicek": c,
                "dp_baris_ini": nilai_kini,
                "dp_baris_atas": nilai_atas,
                "keputusan": "Terpilih (dp[i][c] != dp[i-1][c])" if diambil else "Tidak terpilih (dp[i][c] == dp[i-1][c])",
                "sisa_kapasitas": c_sesudah,
            }
        )
        c = c_sesudah
    return jejak


## Langkah 3: Membungkus hasil perhitungan DP beserta waktu eksekusi untuk ditampilkan di UI
def hitung_ringkasan_dp(barang: list[tuple[str, int, int]], kapasitas_tas: int) -> dict:
    """Menjalankan Dynamic Programming dan merangkum hasil, tabel DP, serta jejak backtracking."""
    mulai = perf_counter()
    indeks_pilihan, tabel_dp = hitung_knapsack(barang, kapasitas_tas)
    jejak_dp = langkah_backtracking_dp(tabel_dp, barang, kapasitas_tas)
    durasi_ms = (perf_counter() - mulai) * 1000

    berat_total = sum(barang[i][1] for i in indeks_pilihan)
    profit_total = tabel_dp[len(barang)][kapasitas_tas]

    return {
        "metode": "Dynamic Programming",
        "barang": barang,
        "kapasitas": kapasitas_tas,
        "terpilih": indeks_pilihan,
        "berat": berat_total,
        "profit": profit_total,
        "sisa": kapasitas_tas - berat_total,
        "waktu_ms": durasi_ms,
        "dp": tabel_dp,
        "jejak_dp": jejak_dp,
        "langkah_greedy": None,
    }


## Fungsi pencetak tabel DP ke layar terminal apabila dijalankan lewat CLI
def tampilkan_tabel(dp, barang, kapasitas):
    """Mencetak seluruh nilai DP, termasuk baris tanpa barang."""
    print("\nTabel Dynamic Programming (baris = jumlah barang yang dipertimbangkan)")
    lebar = max(5, len(str(max(max(baris) for baris in dp))) + 2)
    label_lebar = max(12, max((len(b[0]) for b in barang), default=0) + 3)
    header = "Barang/kap. |" + "".join(f"{c:>{lebar}}" for c in range(kapasitas + 1))
    print(header)
    print("-" * len(header))
    print(f"{'Tidak ada':<{label_lebar}}|" + "".join(f"{nilai:>{lebar}}" for nilai in dp[0]))
    for i, item in enumerate(barang, start=1):
        label = f"{i}. {item[0]}"
        print(f"{label:<{label_lebar}}|" + "".join(f"{nilai:>{lebar}}" for nilai in dp[i]))


## Program utama mode CLI jika file knapsack.py dieksekusi langsung di terminal
def main():
    print("=== 0/1 Knapsack dengan Dynamic Programming ===")
    ## Baca jumlah barang dan atribut tiap barang dari input pengguna
    jumlah = baca_bilangan_bulat("Masukkan jumlah barang: ", minimum=0)

    barang = []
    for i in range(jumlah):
        print(f"\nBarang ke-{i + 1}")
        while True:
            nama = input("Nama barang: ").strip()
            if nama:
                break
            print("Nama barang tidak boleh kosong.")
        berat = baca_bilangan_bulat("Berat (bilangan bulat > 0): ", minimum=1)
        nilai = baca_bilangan_bulat("Nilai (bilangan bulat >= 0): ", minimum=0)
        barang.append((nama, berat, nilai))

    ## Baca kapasitas maksimum tas dan jalankan perhitungan DP
    kapasitas = baca_bilangan_bulat("Masukkan kapasitas maksimum tas: ", minimum=0)
    terpilih, dp = hitung_knapsack(barang, kapasitas)
    terpilih_set = set(terpilih)

    ## Cetak tabel DP dan daftar barang terpilih
    tampilkan_tabel(dp, barang, kapasitas)

    print("\n=== Hasil ===")
    print("Barang terpilih:")
    if terpilih:
        for indeks in terpilih:
            nama, berat, nilai = barang[indeks]
            print(f"- {nama} (berat: {berat}, nilai: {nilai})")
    else:
        print("- Tidak ada barang yang dipilih.")

    print("Barang tidak terpilih:")
    tidak_terpilih = [i for i in range(jumlah) if i not in terpilih_set]
    if tidak_terpilih:
        for indeks in tidak_terpilih:
            nama, berat, nilai = barang[indeks]
            print(f"- {nama} (berat: {berat}, nilai: {nilai})")
    else:
        print("- Tidak ada.")

    total_berat = sum(barang[i][1] for i in terpilih)
    total_nilai = dp[jumlah][kapasitas]
    print(f"\nTotal berat: {total_berat}")
    print(f"Total nilai maksimum: {total_nilai}")


if __name__ == "__main__":
    main()
