"""UI Keseluruhan Aplikasi 0/1 Integer Knapsack (Tema Hijau Dinamis)."""

## Import modul pihak ketiga (Pandas & Streamlit)
import pandas as pd
import streamlit as st

## Import fungsi perhitungan Greedy dari modul tersendiri (greedy.py)
from greedy import (
    METODE_GREEDY,
    format_density,
    hitung_density,
    hitung_ringkasan_greedy,
)
## Import fungsi perhitungan Dynamic Programming dari modul tersendiri (knapsack.py)
from knapsack import hitung_knapsack, hitung_ringkasan_dp
## Import modul UI khusus Animasi Pembelajaran Belanja Natal (ui_animasi.py)
from ui_animasi import DATA_NATAL, tampilkan_ui_animasi

## Langkah 1: Konfigurasi halaman utama Streamlit (layout penuh se-layar & tanpa sidebar)
st.set_page_config(
    page_title="Integer Knapsack — Pembelajaran & Optimasi",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="collapsed",
)

## Langkah 2: Menyuntikkan styling CSS kustom bertema Hijau Dinamis dan ukuran full-width 100%
st.markdown(
    """
    <style>
    :root {
      color-scheme: light;
      --g-950: #052E16;
      --g-900: #064E3B;
      --g-800: #166534;
      --g-700: #15803D;
      --g-600: #16A34A;
      --g-500: #22C55E;
      --g-200: #BBF7D0;
      --g-100: #DCFCE7;
      --g-50:  #F0FDF4;
      --muted: #3F6251;
    }
    html, body, [data-testid="stAppViewContainer"], .stApp {
      background: linear-gradient(180deg, #F0FDF4 0%, #ECFDF5 55%, #F4FBF7 100%) !important;
      color: var(--g-950) !important;
    }
    [data-testid="stHeader"] {
      background: transparent !important;
      height: 1.8rem !important;
      min-height: 0 !important;
    }
    [data-testid="stToolbar"] { color: var(--g-900) !important; }
    [data-testid="stSidebar"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"],
    [data-testid="stExpandSidebarButton"] {
      display: none !important;
    }
    [data-testid="stMain"],
    .main {
      width: 100% !important;
    }
    .block-container,
    [data-testid="stMainBlockContainer"] {
      width: 100% !important;
      max-width: 100% !important;
      padding: 0.65rem 1.75rem 1.6rem !important;
      margin: 0 !important;
      animation: fadeSlideIn 0.38s ease-out;
    }
    hr {
      margin: 0.7rem 0 !important;
    }
    @keyframes fadeSlideIn {
      0% { opacity: 0; transform: translateY(8px); }
      100% { opacity: 1; transform: translateY(0); }
    }

    h1, h2, h3, h4, h5, h6, p, li, label, small,
    [data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"],
    [data-testid="stWidgetLabel"] { color: var(--g-950) !important; }
    [data-testid="stCaptionContainer"] p, .stCaption, [data-testid="stHelp"] {
      color: var(--muted) !important; opacity: 1 !important;
    }
    [data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label {
      color: var(--g-900) !important; font-weight: 700;
    }

    /* Hero Banner Hijau Dinamis Beranimasi */
    .hero {
      position: relative;
      overflow: hidden;
      width: 100%;
      padding: 1.15rem 1.65rem;
      border-radius: 16px;
      background: linear-gradient(125deg, #064E3B 0%, #15803D 48%, #059669 100%);
      background-size: 200% 200%;
      animation: heroEmeraldFlow 8s ease infinite;
      margin-bottom: 0.75rem;
      box-shadow: 0 8px 24px rgba(6, 78, 59, 0.18);
    }
    @keyframes heroEmeraldFlow {
      0% { background-position: 0% 50%; }
      50% { background-position: 100% 50%; }
      100% { background-position: 0% 50%; }
    }
    .hero::after {
      content: "";
      position: absolute;
      width: 240px;
      height: 240px;
      right: -60px;
      top: -80px;
      border-radius: 50%;
      background: radial-gradient(circle, rgba(187,247,208,0.28) 0%, transparent 70%);
      pointer-events: none;
    }
    .eyebrow {
      display: inline-block;
      background: rgba(220, 252, 231, 0.18);
      border: 1px solid rgba(187, 247, 208, 0.42);
      color: #DCFCE7 !important;
      padding: 4px 12px;
      border-radius: 999px;
      letter-spacing: .1em;
      font-size: .74rem;
      font-weight: 750;
      margin-bottom: .4rem;
    }
    .hero h1 {
      color: #FFFFFF !important;
      font-size: clamp(1.45rem, 2.5vw, 1.95rem);
      margin: .15rem 0;
      font-weight: 850;
    }
    .hero p {
      color: rgba(240, 253, 244, 0.94) !important;
      margin: .15rem 0 0;
      line-height: 1.5;
      max-width: 100%;
    }

    .section-title {
      color: var(--g-900) !important;
      font-weight: 800;
      font-size: 1.18rem;
      margin: .8rem 0 .35rem;
      display: flex;
      align-items: center;
      gap: 6px;
    }

    /* Kartu Materi & Konten Dinamis */
    .materi-card {
      background: #FFFFFF;
      border: 1.5px solid var(--g-200);
      border-radius: 16px;
      padding: 1.3rem 1.45rem;
      margin-bottom: 1rem;
      box-shadow: 0 4px 14px rgba(21, 128, 61, 0.055);
      transition: transform 0.22s ease, box-shadow 0.22s ease, border-color 0.22s ease;
    }
    .materi-card:hover {
      transform: translateY(-3px);
      border-color: #86EFAC;
      box-shadow: 0 10px 24px rgba(21, 128, 61, 0.12);
    }
    .materi-card h3 {
      margin-top: 0;
      font-size: 1.14rem;
      color: var(--g-900) !important;
    }

    .greedy-box {
      background: linear-gradient(180deg, #FFFFFF 0%, #F0FDF4 100%);
      border: 1.5px solid var(--g-200);
      border-top: 4px solid var(--g-600);
      border-radius: 14px;
      padding: 1.05rem 1.15rem;
      height: 100%;
      transition: transform 0.22s ease, box-shadow 0.22s ease;
    }
    .greedy-box:hover {
      transform: translateY(-3px);
      box-shadow: 0 8px 20px rgba(22, 163, 74, 0.13);
    }

    .step-log-item {
      background: #FFFFFF;
      border: 1px solid var(--g-200);
      border-left: 4px solid var(--g-600);
      border-radius: 11px;
      padding: .78rem 1rem;
      margin-bottom: .55rem;
      font-size: .93rem;
      transition: transform 0.16s ease;
    }
    .step-log-item:hover { transform: translateX(3px); }
    .step-log-item.skip {
      border-left-color: #DC2626;
      background: #FFFBFB;
    }

    /* Kartu Metrik Dinamis */
    div[data-testid="stMetric"] {
      background: #FFFFFF;
      border: 1.5px solid var(--g-200);
      border-top: 3.5px solid var(--g-600);
      padding: .9rem 1rem;
      border-radius: 13px;
      box-shadow: 0 3px 10px rgba(21, 128, 61, 0.05);
      transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    div[data-testid="stMetric"]:hover {
      transform: translateY(-2px);
      box-shadow: 0 8px 18px rgba(21, 128, 61, 0.12);
    }
    [data-testid="stMetricLabel"], [data-testid="stMetricLabel"] p {
      color: var(--muted) !important; opacity: 1 !important; font-weight: 600;
    }
    [data-testid="stMetricValue"] {
      color: var(--g-900) !important; font-weight: 800; font-size: 1.35rem !important;
    }
    [data-testid="stMetric"]:first-child [data-testid="stMetricValue"] {
      color: var(--g-700) !important;
    }

    /* Input & Tabel Hijau */
    div[data-baseweb="input"] > div, div[data-baseweb="textarea"] > div,
    div[data-baseweb="select"] > div, [data-testid="stNumberInput"] button {
      background: #FFFFFF !important;
      color: var(--g-950) !important;
      border-color: #86EFAC !important;
    }
    input, textarea, [data-baseweb="select"] *, [data-testid="stNumberInput"] button {
      color: var(--g-950) !important;
      -webkit-text-fill-color: var(--g-950) !important;
    }
    div[data-baseweb="input"]:focus-within > div, div[data-baseweb="select"]:focus-within > div {
      border-color: var(--g-600) !important;
      box-shadow: 0 0 0 2px rgba(22, 163, 74, 0.22) !important;
    }
    [data-testid="stDataEditor"], [data-testid="stDataFrame"] {
      background: #FFFFFF !important;
      border: 1.5px solid var(--g-200);
      border-radius: 12px;
      overflow: hidden;
      --gdg-bg-cell: #FFFFFF;
      --gdg-bg-cell-medium: #F0FDF4;
      --gdg-bg-header: #DCFCE7;
      --gdg-bg-header-has-focus: #BBF7D0;
      --gdg-text-dark: #052E16;
      --gdg-text-medium: #3F6251;
      --gdg-text-light: #3F6251;
      --gdg-border-color: #BBF7D0;
      --gdg-accent-color: #16A34A;
      --gdg-header-font: 700 13px sans-serif;
    }
    [data-testid="stDataFrame"] [role="grid"], [data-testid="stDataFrame"] table {
      color: var(--g-950) !important;
    }

    /* Tombol Hijau Dinamis */
    div.stButton > button {
      color: var(--g-800) !important;
      background: #FFFFFF !important;
      border: 1.5px solid #86EFAC !important;
      border-radius: 11px;
      font-weight: 700;
      transition: all 0.2s cubic-bezier(0.22, 1, 0.36, 1);
    }
    div.stButton > button:hover {
      color: var(--g-950) !important;
      border-color: var(--g-600) !important;
      background: var(--g-100) !important;
      transform: translateY(-2px);
      box-shadow: 0 5px 14px rgba(22, 163, 74, 0.14);
    }
    div.stButton > button[kind="primary"] {
      color: #FFFFFF !important;
      background: linear-gradient(135deg, #15803D 0%, #16A34A 100%) !important;
      border-color: #15803D !important;
      box-shadow: 0 4px 14px rgba(22, 163, 74, 0.28);
    }
    div.stButton > button[kind="primary"]:hover {
      background: linear-gradient(135deg, #166534 0%, #15803D 100%) !important;
      box-shadow: 0 6px 18px rgba(22, 163, 74, 0.38);
    }
    div.stButton > button[kind="primary"] p,
    div.stButton > button[kind="primary"] span { color: #FFFFFF !important; }

    [data-testid="stAlert"] { border-radius: 12px; }
    [data-testid="stExpander"] {
      background: #FFFFFF;
      border: 1.5px solid var(--g-200);
      border-radius: 12px;
    }
    @media (max-width: 640px) {
      .block-container,
      [data-testid="stMainBlockContainer"] { padding: 0.6rem 0.75rem 1.5rem !important; }
      .hero { padding: 1rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)

## Daftar 3 menu utama aplikasi pembelajaran
DAFTAR_MENU = [
    "📚 Materi Integer Knapsack",
    "🎄 Animasi Pembelajaran (Belanja Natal)",
    "📊 Tabel & Langkah Greedy",
]

## Data barang awal (default) untuk kalkulator pada Menu 3
DATA_DEFAULT = [
    {"Nama barang": "Laptop", "Berat": 3, "Nilai": 9},
    {"Nama barang": "Buku", "Berat": 2, "Nilai": 5},
    {"Nama barang": "Kamera", "Berat": 4, "Nilai": 8},
]


## Langkah 3: Fungsi penghubung UI untuk menjalankan metode Greedy/DP dan memverifikasi keoptimalannya
def jalankan_metode(nama_metode: str, barang: list[tuple[str, int, int]], kapasitas_tas: int) -> dict:
    """Menjalankan perhitungan Greedy (dari greedy.py) atau DP (dari knapsack.py) dan mengevaluasi keoptimalan."""
    ## Jalankan algoritma sesuai pilihan pengguna
    if nama_metode == "Dynamic Programming":
        ringkasan = hitung_ringkasan_dp(barang, kapasitas_tas)
    else:
        ringkasan = hitung_ringkasan_greedy(nama_metode, barang, kapasitas_tas)

    ## Hitung solusi eksak Dynamic Programming sebagai pembanding apakah solusi sudah optimal
    indeks_opt, dp_opt = hitung_knapsack(barang, kapasitas_tas)
    profit_optimal = dp_opt[len(barang)][kapasitas_tas]
    berat_optimal = sum(barang[i][1] for i in indeks_opt)

    ## Gabungkan informasi pembanding optimal ke dalam dictionary hasil
    ringkasan.update(
        {
            "profit_optimal": profit_optimal,
            "berat_optimal": berat_optimal,
            "terpilih_optimal": indeks_opt,
            "apakah_optimal": ringkasan["profit"] == profit_optimal,
        }
    )
    return ringkasan


## Langkah 4: Fungsi pemuat preset data (Default / Belanja Natal / Reset) secara bersih ke session_state
def muat_preset_data(daftar_baris: list[dict], kapasitas_awal: int, metode_awal: str = "Greedy by Density"):
    """Memuat ulang data barang dan kapasitas (K) secara bersih dengan versi widget baru."""
    st.session_state.barang = [dict(baris) for baris in daftar_baris]
    st.session_state.kapasitas = kapasitas_awal
    st.session_state.perbandingan = None
    ## Naikkan nomor versi key widget agar komponen input di browser ikut diperbarui bersih
    st.session_state.versi_form = st.session_state.get("versi_form", 0) + 1
    st.session_state.versi_editor = st.session_state.get("versi_editor", 0) + 1
    st.session_state.versi_k = st.session_state.get("versi_k", 0) + 1
    barang_tuple = [(r["Nama barang"], int(r["Berat"]), int(r["Nilai"])) for r in st.session_state.barang]
    metode_aktif = st.session_state.get("metode_pilihan", metode_awal)
    st.session_state.hasil = jalankan_metode(metode_aktif, barang_tuple, kapasitas_awal)


## Fungsi pengubah menu aktif saat tombol tab atas ditekan
def pindah_menu(indeks_menu: int):
    """Berpindah ke menu utama yang dipilih."""
    st.session_state.menu_aktif = DAFTAR_MENU[indeks_menu]


## Inisialisasi nilai awal session_state saat aplikasi pertama kali dibuka
if "menu_aktif" not in st.session_state:
    st.session_state.menu_aktif = DAFTAR_MENU[0]

if "barang" not in st.session_state:
    muat_preset_data(DATA_DEFAULT, kapasitas_awal=5)

if "perbandingan" not in st.session_state:
    st.session_state.perbandingan = None


## ==================== LANGKAH 5: HEADER HERO & TAB NAVIGASI 3 MENU ====================
st.markdown(
    """
    <div class="hero">
      <div class="eyebrow">🌿 OPTIMASI KOMBINATORIAL • ANALISIS ALGORITMA</div>
      <h1>0/1 INTEGER KNAPSACK</h1>
      <p>Eksplorasi interaktif konsep <b>0/1 Integer Knapsack</b>, simulasi animasi <b>Algoritma Greedy</b>
      bertema keranjang belanja Natal, serta tabel penelusuran langkah demi langkah.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

nav_cols = st.columns(3)
for idx_m, label_menu in enumerate(DAFTAR_MENU):
    with nav_cols[idx_m]:
        aktif = st.session_state.menu_aktif == label_menu
        if st.button(
            label_menu,
            key=f"top_nav_{idx_m}",
            type="primary" if aktif else "secondary",
            width="stretch",
        ):
            pindah_menu(idx_m)
            st.rerun()

st.divider()


## ==============================================================================
## LANGKAH 6 — MENU 1: UI MATERI INTEGER KNAPSACK
## ==============================================================================
def tampilkan_menu_materi():
    ## Bagian 6a: Penjelasan konsep dasar 0/1 Integer Knapsack
    st.markdown(
        """
        <div class="materi-card">
          <h3>1. Pengertian Masalah 0/1 Integer Knapsack</h3>
          <p>
            <b>0/1 Integer Knapsack Problem</b> merupakan persoalan optimasi kombinatorial di mana terdapat
            <b>n barang</b> dengan masing-masing <b>berat</b> (<i>w<sub>i</sub></i>) dan <b>nilai/profit</b>
            (<i>v<sub>i</sub></i>), serta sebuah wadah atau keranjang berkapasitas maksimum <i>W</i>.
          </p>
          <p style="margin-bottom:0;">
            Tujuan utamanya adalah memilih kombinasi barang agar <b>total nilai maksimum</b> tanpa melebihi
            kapasitas <i>W</i>. Sifat <b>0/1 (Integer)</b> berarti setiap barang hanya bisa
            <b>diambil utuh (1)</b> atau <b>tidak diambil sama sekali (0)</b> — tidak boleh dibagi menjadi pecahan.
          </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_rumus, col_beda = st.columns([1.05, 1])
    with col_rumus:
        st.markdown('<div class="section-title">📐 Formulasi Matematis</div>', unsafe_allow_html=True)
        st.latex(r"\text{Maksimalkan } Z = \sum_{i=1}^{n} v_i x_i")
        st.latex(r"\text{Dengan kendala: } \sum_{i=1}^{n} w_i x_i \le W, \quad x_i \in \{0, 1\}")
        st.caption(
            "n = jumlah barang, W = kapasitas maksimum keranjang, "
            "w_i = berat barang ke-i, v_i = nilai/profit barang ke-i, dan x_i ∈ {0, 1}."
        )

    with col_beda:
        st.markdown('<div class="section-title">⚖️ 0/1 Knapsack vs Fractional Knapsack</div>', unsafe_allow_html=True)
        df_beda = pd.DataFrame(
            [
                {
                    "Aspek": "Sifat Barang",
                    "0/1 Integer Knapsack": "Utuh / diskrit (x ∈ {0, 1})",
                    "Fractional Knapsack": "Bisa diambil pecahan (0 ≤ x ≤ 1)",
                },
                {
                    "Aspek": "Sifat Algoritma Greedy",
                    "0/1 Integer Knapsack": "Heuristik (Tidak selalu optimal)",
                    "Fractional Knapsack": "Selalu optimal (Greedy by Density)",
                },
                {
                    "Aspek": "Metode Solusi Optimal",
                    "0/1 Integer Knapsack": "Dynamic Programming / Branch & Bound",
                    "Fractional Knapsack": "Greedy by Density",
                },
            ]
        )
        st.dataframe(df_beda, hide_index=True, width="stretch")

    st.markdown('<div class="section-title">🌿 2. Tiga Variasi Algoritma Greedy pada 0/1 Knapsack</div>', unsafe_allow_html=True)
    st.write(
        "Pendekatan **Greedy** mengurutkan seluruh barang satu kali menurut kriteria prioritas lokal "
        "(*locally optimal choice*), lalu mengambil barang secara berurutan selama sisa kapasitas masih mencukupi."
    )

    g_cols = st.columns(3)
    with g_cols[0]:
        st.markdown(
            """
            <div class="greedy-box">
              <b>💰 Greedy by Profit</b>
              <p style="font-size:.9rem;margin:.45rem 0;">
                Mengurutkan barang dari <b>nilai (profit) terbesar ke terkecil</b>.
              </p>
              <p style="font-size:.86rem;color:#3F6251;margin:0;">
                <b>Kelemahan:</b> Barang bernilai besar sering kali berukuran berat sehingga cepat menghabiskan kapasitas
                dan menghalangi kombinasi beberapa barang sedang yang total nilainya lebih unggul.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with g_cols[1]:
        st.markdown(
            """
            <div class="greedy-box">
              <b>🪶 Greedy by Weight</b>
              <p style="font-size:.9rem;margin:.45rem 0;">
                Mengurutkan barang dari <b>berat paling ringan ke paling berat</b>.
              </p>
              <p style="font-size:.86rem;color:#3F6251;margin:0;">
                <b>Kelemahan:</b> Memuat banyak barang ringan, tetapi sering mengorbankan barang yang sedikit lebih berat
                dengan nilai jauh lebih tinggi.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with g_cols[2]:
        st.markdown(
            """
            <div class="greedy-box">
              <b>📈 Greedy by Density</b>
              <p style="font-size:.9rem;margin:.45rem 0;">
                Mengurutkan barang dari <b>rasio Nilai / Berat (<i>v<sub>i</sub> / w<sub>i</sub></i>) terbesar</b>.
              </p>
              <p style="font-size:.86rem;color:#3F6251;margin:0;">
                <b>Kelemahan:</b> Tetap dapat meninggalkan sisa kapasitas tanggung (<i>idle capacity</i>) pada kasus 0/1
                sehingga hasilnya belum tentu optimal.
              </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")
    st.markdown(
        """
        <div class="materi-card">
          <h3>3. Kapan Greedy Optimal dan Tidak Optimal? (Studi Kasus Belanja Natal)</h3>
          <p>
            Dengan 5 belanjaan Natal — <b>Kue Kering</b> (2 kg, nilai 12), <b>Coca-Cola</b> (3 kg, nilai 14),
            <b>Bolu</b> (4 kg, nilai 21), <b>Baju Natal</b> (5 kg, nilai 25), dan <b>Pohon Natal</b> (6 kg, nilai 27):
          </p>
          <ul>
            <li>Pada <b>Kapasitas 10 kg</b>, ketiga Greedy <b>tidak optimal</b>: Greedy by Profit memperoleh <b>48</b>,
            Greedy by Weight memperoleh <b>47</b>, dan Greedy by Density memperoleh <b>47</b>, sedangkan kombinasi optimal mencapai <b>51</b>
            (Kue Kering + Coca-Cola + Baju Natal).</li>
            <li>Pada <b>Kapasitas 11 kg</b>, <b>Greedy by Density mencapai solusi optimal (58)</b> melalui kombinasi
            Kue Kering + Bolu + Baju Natal, sementara kedua Greedy lainnya belum optimal.</li>
          </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown('<div class="section-title">🧮 4. Dynamic Programming (Solusi Eksak Optimal)</div>', unsafe_allow_html=True)
    st.write(
        "**Dynamic Programming (DP)** membangun tabel `dp[i][c]` untuk mengevaluasi pilihan melewatkan atau mengambil "
        "setiap barang ke-`i` pada setiap kapasitas `c` (`0 ≤ c ≤ W`), sehingga selalu menjamin nilai maksimum:"
    )
    st.latex(
        r"dp[i][c] = \begin{cases} "
        r"dp[i-1][c], & \text{jika } w_i > c \\ "
        r"\max\big(dp[i-1][c],\; dp[i-1][c - w_i] + v_i\big), & \text{jika } w_i \le c "
        r"\end{cases}"
    )

    df_ringkasan = pd.DataFrame(
        [
            {
                "Algoritma": "Greedy by Profit",
                "Aturan Prioritas": "Profit terbesar → terkecil",
                "Kompleksitas Waktu": "O(n log n)",
                "Kompleksitas Ruang": "O(n)",
                "Jaminan Keoptimalan": "Heuristik (Tidak selalu optimal)",
            },
            {
                "Algoritma": "Greedy by Weight",
                "Aturan Prioritas": "Berat terkecil → terbesar",
                "Kompleksitas Waktu": "O(n log n)",
                "Kompleksitas Ruang": "O(n)",
                "Jaminan Keoptimalan": "Heuristik (Tidak selalu optimal)",
            },
            {
                "Algoritma": "Greedy by Density",
                "Aturan Prioritas": "Rasio Profit/Berat terbesar",
                "Kompleksitas Waktu": "O(n log n)",
                "Kompleksitas Ruang": "O(n)",
                "Jaminan Keoptimalan": "Heuristik (Tidak selalu optimal)",
            },
            {
                "Algoritma": "Dynamic Programming",
                "Aturan Prioritas": "Tabel sub-masalah dp[i][c]",
                "Kompleksitas Waktu": "O(n × W)",
                "Kompleksitas Ruang": "O(n × W)",
                "Jaminan Keoptimalan": "Pasti Optimal (Eksak)",
            },
        ]
    )
    st.dataframe(df_ringkasan, hide_index=True, width="stretch")

    cta_cols = st.columns(2)
    with cta_cols[0]:
        if st.button("🎄 Buka Animasi Pembelajaran (Belanja Natal) →", type="primary", width="stretch"):
            pindah_menu(1)
            st.rerun()
    with cta_cols[1]:
        if st.button("📊 Buka Tabel & Langkah Greedy →", width="stretch"):
            pindah_menu(2)
            st.rerun()


## ==============================================================================
## LANGKAH 7 — MENU 3: UI TABEL & PENELUSURAN LANGKAH GREEDY
## ==============================================================================
def render_tabel_langkah_greedy(langkah_list: list[dict], nama_metode: str, kapasitas_k: int):
    """Merender urutan sorting, tabel iterasi langkah demi langkah Greedy beserta nilai K, dan narasi tiap langkah."""
    aturan_deskripsi = {
        "Greedy by Profit": "Barang diurutkan berdasarkan **Nilai (Profit) terbesar ke terkecil**.",
        "Greedy by Weight": "Barang diurutkan berdasarkan **Berat terkecil (paling ringan) ke terbesar**.",
        "Greedy by Density": "Barang diurutkan berdasarkan **Rasio Density (`Profit / Berat`) terbesar ke terkecil**.",
    }

    ## Tahap 7a: Tampilkan tabel hasil pengurutan prioritas barang (Sorting)
    st.markdown("#### Tahap 1 — Pengurutan Prioritas Barang (Sorting)")
    st.caption(aturan_deskripsi.get(nama_metode, ""))

    df_urut = pd.DataFrame(
        [
            {
                "Prioritas": f"#{item['langkah']}",
                "Urutan Awal": f"Barang ke-{item['indeks_awal'] + 1}",
                "Nama Barang": item["nama"],
                "Berat (w)": item["berat"],
                "Profit (p)": item["profit"],
                "Density (p/w)": format_density(item["density"]),
            }
            for item in langkah_list
        ]
    )
    st.dataframe(df_urut, hide_index=True, width="stretch")

    ## Tahap 7b: Tampilkan tabel langkah demi langkah pengujian kapasitas K dan keputusan Greedy
    st.markdown(f"#### Tahap 2 — Tabel Langkah demi Langkah Pemilihan Greedy (`K = {kapasitas_k}`)")
    st.caption(
        f"Kapasitas awal Knapsack adalah **K = {kapasitas_k}**. Pada setiap langkah, periksa apakah `Berat <= Sisa K`."
    )

    df_langkah = pd.DataFrame(
        [
            {
                "Langkah": f"Langkah {item['langkah']}",
                "Barang Diperiksa": item["nama"],
                "Berat (w)": item["berat"],
                "Profit (p)": item["profit"],
                "Density": format_density(item["density"]),
                "Kapasitas (K)": kapasitas_k,
                "Sisa K Awal": item["sisa_sebelum"],
                "Uji Muat (w <= Sisa K?)": item["uji_kapasitas"],
                "Keputusan": item["keputusan"],
                "Sisa K Akhir": item["sisa_sesudah"],
                "Berat Kumulatif": item["berat_kumulatif"],
                "Profit Kumulatif": item["profit_kumulatif"],
            }
            for item in langkah_list
        ]
    )

    st.dataframe(
        df_langkah.style.map(
            lambda kep: (
                "color: #064E3B; background-color: #DCFCE7; font-weight: 700"
                if kep == "Diambil"
                else "color: #991B1B; background-color: #FEE2E2; font-weight: 600"
            ),
            subset=["Keputusan"],
        ),
        hide_index=True,
        width="stretch",
    )

    ## Tahap 7c: Tampilkan rincian penjelasan naratif untuk setiap langkah pemeriksaan
    with st.expander(f"📝 Rincian Penjelasan Tiap Langkah Greedy (K = {kapasitas_k})", expanded=True):
        for item in langkah_list:
            kelas = "step-log-item" if item["muat"] else "step-log-item skip"
            ikon = "✅" if item["muat"] else "❌"
            tindakan = (
                f"<b>DIAMBIL</b> → Sisa kapasitas <b>K</b> menjadi <b>{item['sisa_sesudah']}</b> "
                f"(<code>{item['sisa_sebelum']} - {item['berat']}</code>), akumulasi profit = <b>{item['profit_kumulatif']}</b>."
                if item["muat"]
                else f"<b>DILEWATI</b> karena berat barang ({item['berat']}) melebihi sisa <b>K</b> ({item['sisa_sebelum']}). "
                f"Sisa <b>K</b> tetap <b>{item['sisa_sesudah']}</b>."
            )
            st.markdown(
                f"""
                <div class="{kelas}">
                  {ikon} <b>Langkah {item['langkah']} — {item['nama']}</b>
                  (Berat: <b>{item['berat']}</b>, Profit: <b>{item['profit']}</b>, Density: <b>{format_density(item['density'])}</b>)<br>
                  Uji terhadap sisa <b>K</b>: <code>{item['uji_kapasitas']}</code> → {tindakan}
                </div>
                """,
                unsafe_allow_html=True,
            )


## Fungsi validasi data tabel editor agar input pengguna selalu berupa bilangan bulat valid
def validasi_editor(dataframe: pd.DataFrame) -> tuple[list[dict], list[dict], list[str]]:
    """Memvalidasi tabel editor tanpa menghapus baris yang sedang diedit."""
    baris_mentah = []
    baris_valid = []
    errors = []

    for nomor, baris in enumerate(dataframe.to_dict("records"), start=1):
        nama_raw = baris.get("Nama barang", "")
        nama = "" if pd.isna(nama_raw) else str(nama_raw).strip()
        berat_raw = baris.get("Berat")
        nilai_raw = baris.get("Nilai")

        baris_mentah.append(
            {
                "Nama barang": nama,
                "Berat": 0 if pd.isna(berat_raw) else berat_raw,
                "Nilai": 0 if pd.isna(nilai_raw) else nilai_raw,
            }
        )

        baris_ok = True
        if not nama:
            errors.append(f"Nama barang pada baris {nomor} belum diisi.")
            baris_ok = False

        if pd.isna(berat_raw):
            errors.append(f"Berat barang pada baris {nomor} belum diisi.")
            baris_ok = False
        elif float(berat_raw) != int(berat_raw) or int(berat_raw) < 0:
            errors.append(f"Berat barang pada baris {nomor} harus bilangan bulat tidak negatif.")
            baris_ok = False

        if pd.isna(nilai_raw):
            errors.append(f"Nilai barang pada baris {nomor} belum diisi.")
            baris_ok = False
        elif float(nilai_raw) != int(nilai_raw) or int(nilai_raw) < 0:
            errors.append(f"Nilai barang pada baris {nomor} harus bilangan bulat tidak negatif.")
            baris_ok = False

        if baris_ok:
            baris_valid.append({"Nama barang": nama, "Berat": int(berat_raw), "Nilai": int(nilai_raw)})

    return baris_mentah, baris_valid, errors


## Fungsi utama perender halaman Menu 3 (Input Data, Nilai K, Hasil, Langkah Greedy/DP, & Perbandingan)
def tampilkan_menu_tabel():
    versi_form = st.session_state.setdefault("versi_form", 1)
    versi_editor = st.session_state.setdefault("versi_editor", 1)

    ## Bagian input preset contoh data barang (Default 3 barang atau Belanja Natal 5 barang)
    head_col, preset_col1, preset_col2 = st.columns([2.3, 1.4, 1.5])
    with head_col:
        st.markdown('<div class="section-title">📦 Data Barang dan Kapasitas Knapsack (K)</div>', unsafe_allow_html=True)
        st.caption("Tentukan nilai kapasitas K serta edit nama, berat, dan nilai barang langsung pada tabel.")
    with preset_col1:
        st.write("")
        if st.button("📂 Preset Default (3 Barang, K = 5)", width="stretch"):
            muat_preset_data(DATA_DEFAULT, kapasitas_awal=5)
            st.rerun()
    with preset_col2:
        st.write("")
        if st.button("🎄 Preset Belanja Natal (5 Barang, K = 10)", width="stretch"):
            muat_preset_data(DATA_NATAL, kapasitas_awal=10)
            st.rerun()

    ## Input penentu nilai kapasitas K dan jumlah barang (n)
    inp_cols = st.columns(2)
    with inp_cols[0]:
        kapasitas = st.number_input(
            "🎯 Nilai K — Kapasitas Maksimum Tas / Keranjang",
            min_value=0,
            step=1,
            value=int(st.session_state.kapasitas),
            key=f"input_kapasitas_{versi_form}",
        )
        st.session_state.kapasitas = int(kapasitas)

    with inp_cols[1]:
        jumlah_input = st.number_input(
            "📦 Jumlah Barang (n)",
            min_value=0,
            max_value=100,
            step=1,
            value=len(st.session_state.barang),
            key=f"jumlah_barang_input_{versi_form}",
        )

    ## Sesuaikan jumlah baris tabel apabila pengguna mengubah angka Jumlah Barang (n)
    if jumlah_input != len(st.session_state.barang):
        rows_baru = list(st.session_state.barang[:jumlah_input])
        while len(rows_baru) < jumlah_input:
            rows_baru.append({"Nama barang": f"Barang {len(rows_baru) + 1}", "Berat": 1, "Nilai": 0})
        st.session_state.barang = rows_baru
        versi_editor += 1
        st.session_state.versi_editor = versi_editor

    ## Tampilkan tabel editor interaktif untuk mengubah Nama barang, Berat, dan Nilai (Profit)
    df_barang = pd.DataFrame(st.session_state.barang, columns=["Nama barang", "Berat", "Nilai"])
    edited = st.data_editor(
        df_barang,
        key=f"editor_barang_{versi_form}_{versi_editor}",
        hide_index=True,
        num_rows="fixed",
        width="stretch",
        column_config={
            "Nama barang": st.column_config.TextColumn("Nama barang", required=True),
            "Berat": st.column_config.NumberColumn("Berat", min_value=0, step=1, format="%d", required=True),
            "Nilai": st.column_config.NumberColumn("Nilai (Profit)", min_value=0, step=1, format="%d", required=True),
        },
    )

    kolom_tombol = st.columns([1.2, 1.2, 4.6])
    with kolom_tombol[0]:
        tambah = st.button("+ Tambah barang", width="stretch")
    with kolom_tombol[1]:
        hapus = st.button("- Hapus barang", width="stretch", disabled=len(edited) == 0)

    rows_mentah, rows_valid, errors = validasi_editor(edited)

    if tambah or hapus:
        if tambah:
            rows_mentah.append({"Nama barang": f"Barang {len(rows_mentah) + 1}", "Berat": 1, "Nilai": 0})
        elif hapus and rows_mentah:
            rows_mentah.pop()
        st.session_state.barang = rows_mentah
        st.session_state.versi_form = versi_form + 1
        st.session_state.versi_editor = versi_editor + 1
        st.rerun()

    st.session_state.barang = rows_mentah

    ## Pilihan metode algoritma (3 variasi Greedy atau Dynamic Programming) & tombol eksekusi
    st.markdown('<div class="section-title">⚙️ Pilih Metode Algoritma</div>', unsafe_allow_html=True)
    metode_pilihan = st.radio(
        "Metode yang digunakan saat optimasi dan penelusuran langkah",
        [*METODE_GREEDY, "Dynamic Programming"],
        horizontal=True,
        key="metode_pilihan",
    )

    aksi = st.columns([1.8, 1, 4.2])
    with aksi[0]:
        hitung = st.button(f"Hitung & Tampilkan Langkah (K = {int(kapasitas)})", type="primary", width="stretch")
    with aksi[1]:
        reset = st.button("Reset", width="stretch")

    if reset:
        muat_preset_data(DATA_DEFAULT, kapasitas_awal=5)
        st.rerun()

    barang_sekarang = [(r["Nama barang"], r["Berat"], r["Nilai"]) for r in rows_valid]

    ## Jalankan perhitungan apabila data valid lalu tampilkan metrik hasil & tabel langkah
    if errors:
        for pesan in errors:
            st.error(pesan)
    elif hitung or st.session_state.get("hasil") is None:
        st.session_state.hasil = jalankan_metode(metode_pilihan, barang_sekarang, int(kapasitas))
    else:
        hasil_lama = st.session_state.hasil
        if (
            hasil_lama["metode"] != metode_pilihan
            or hasil_lama["barang"] != barang_sekarang
            or hasil_lama["kapasitas"] != int(kapasitas)
        ):
            st.session_state.hasil = jalankan_metode(metode_pilihan, barang_sekarang, int(kapasitas))

    hasil = st.session_state.hasil if not errors else None
    if hasil is not None:
        st.divider()
        st.markdown('<div class="section-title">🏆 Hasil Optimasi</div>', unsafe_allow_html=True)
        st.caption(f"Metode aktif: **{hasil['metode']}**")

        ringkasan = st.columns(6)
        ringkasan[0].metric("Total Profit", hasil["profit"])
        ringkasan[1].metric("Profit Optimal (DP)", hasil["profit_optimal"])
        ringkasan[2].metric("Total Berat / K", f"{hasil['berat']} / {hasil['kapasitas']}")
        ringkasan[3].metric("Sisa Kapasitas (Sisa K)", hasil["sisa"])
        ringkasan[4].metric("Status Solusi", "Optimal ✅" if hasil["apakah_optimal"] else "Belum Optimal ⚠️")
        ringkasan[5].metric("Waktu Eksekusi", f"{hasil['waktu_ms']:.4f} ms")

        if hasil["apakah_optimal"]:
            st.success(
                f"Metode **{hasil['metode']}** menghasilkan total profit **{hasil['profit']}** yang **SUDAH OPTIMAL** "
                f"(sama dengan nilai maksimum Dynamic Programming)."
            )
        else:
            nama_opt = ", ".join(hasil["barang"][i][0] for i in hasil["terpilih_optimal"]) or "Tidak ada"
            selisih = hasil["profit_optimal"] - hasil["profit"]
            st.warning(
                f"Metode **{hasil['metode']}** menghasilkan profit **{hasil['profit']}**, **BELUM OPTIMAL** "
                f"(selisih **-{selisih}** dari solusi optimal Dynamic Programming = **{hasil['profit_optimal']}** "
                f"melalui kombinasi: *{nama_opt}*)."
            )

        if not hasil["terpilih"] and hasil["barang"]:
            st.info("Tidak ada barang yang dapat dipilih untuk kapasitas ini.")

        st.divider()
        if hasil["langkah_greedy"] is not None:
            st.markdown(
                f'<div class="section-title">🪜 Langkah-Langkah Proses {hasil["metode"]} (K = {hasil["kapasitas"]})</div>',
                unsafe_allow_html=True,
            )
            if hasil["langkah_greedy"]:
                render_tabel_langkah_greedy(hasil["langkah_greedy"], hasil["metode"], hasil["kapasitas"])
            else:
                st.info("Belum ada data barang untuk ditelusuri.")
        elif hasil["dp"] is not None:
            st.markdown(
                '<div class="section-title">🪜 Langkah-Langkah Proses Dynamic Programming</div>',
                unsafe_allow_html=True,
            )
            st.markdown("#### Tahap 1 — Tabel Nilai Maksimum `dp[i][c]`")
            label_baris = ["0 barang (Kosong)"] + [
                f"{i}. {hasil['barang'][i - 1][0]} (B:{hasil['barang'][i - 1][1]}, N:{hasil['barang'][i - 1][2]})"
                for i in range(1, len(hasil["barang"]) + 1)
            ]
            tabel_tampilan = pd.DataFrame(
                hasil["dp"],
                index=label_baris,
                columns=[f"Kap {c}" for c in range(hasil["kapasitas"] + 1)],
            )
            tabel_tampilan.index.name = "Barang Dipertimbangkan"
            st.dataframe(tabel_tampilan, width="stretch")

            if hasil["jejak_dp"]:
                st.markdown("#### Tahap 2 — Langkah Penelusuran Balik (Backtracking)")
                df_jejak = pd.DataFrame(
                    [
                        {
                            "Langkah": f"Langkah {j['langkah']}",
                            "Baris Barang": f"Baris {j['baris_ke']} ({j['nama']})",
                            "Kapasitas Dicek (c)": j["kapasitas_dicek"],
                            "Nilai dp[i][c]": j["dp_baris_ini"],
                            "Nilai dp[i-1][c]": j["dp_baris_atas"],
                            "Keputusan": j["keputusan"],
                            "Sisa Kapasitas Berikutnya": j["sisa_kapasitas"],
                        }
                        for j in hasil["jejak_dp"]
                    ]
                )
                st.dataframe(df_jejak, hide_index=True, width="stretch")

        st.divider()
        dipilih = set(hasil["terpilih"])
        st.markdown('<div class="section-title">📋 Daftar Status Akhir Barang</div>', unsafe_allow_html=True)
        hasil_tabel = pd.DataFrame(
            [
                {
                    "Nama barang": nama,
                    "Berat": berat,
                    "Profit": profit,
                    "Density (Profit/Berat)": format_density(hitung_density(berat, profit)),
                    "Status": "Terpilih" if i in dipilih else "Tidak terpilih",
                }
                for i, (nama, berat, profit) in enumerate(hasil["barang"])
            ]
        )
        pilihan_col, bukan_col = st.columns(2)
        with pilihan_col:
            st.markdown("**Barang terpilih**")
            st.write(", ".join(hasil["barang"][i][0] for i in hasil["terpilih"]) or "Tidak ada")
        with bukan_col:
            st.markdown("**Barang tidak terpilih**")
            st.write(", ".join(item[0] for i, item in enumerate(hasil["barang"]) if i not in dipilih) or "Tidak ada")

        if not hasil_tabel.empty:
            st.dataframe(
                hasil_tabel.style.map(
                    lambda status: (
                        "color: #064E3B; background-color: #DCFCE7; font-weight: 700"
                        if status == "Terpilih"
                        else "color: #3F6251; background-color: #F0FDF4"
                    ),
                    subset=["Status"],
                ),
                hide_index=True,
                width="stretch",
            )

    ## Bagian perbandingan keempat metode sekaligus (DP vs 3 Greedy) dalam tabel, grafik, dan tab langkah
    st.divider()
    st.markdown('<div class="section-title">📊 Perbandingan Semua Metode Sekaligus</div>', unsafe_allow_html=True)
    st.caption("Jalankan keempat metode pada data yang sama untuk membandingkan hasil akhir serta langkah tiap Greedy.")
    bandingkan = st.button("Bandingkan Semua Metode", width="content")
    if bandingkan:
        ## Jalankan keempat metode sekaligus apabila seluruh baris data barang valid
        if errors:
            st.session_state.perbandingan = None
        else:
            hasil_semua = [
                jalankan_metode(nama, barang_sekarang, int(kapasitas))
                for nama in ["Dynamic Programming", "Greedy by Profit", "Greedy by Density", "Greedy by Weight"]
            ]
            st.session_state.perbandingan = {
                "barang": barang_sekarang,
                "kapasitas": int(kapasitas),
                "hasil": hasil_semua,
            }

    perbandingan = st.session_state.perbandingan
    if perbandingan is not None and not errors:
        baris_perbandingan = []
        for item_hasil in perbandingan["hasil"]:
            names = [perbandingan["barang"][i][0] for i in item_hasil["terpilih"]]
            status_opt = (
                "Optimal (Eksak DP)"
                if item_hasil["metode"] == "Dynamic Programming"
                else ("Heuristik — Optimal ✅" if item_hasil["apakah_optimal"] else "Heuristik — Belum Optimal ⚠️")
            )
            baris_perbandingan.append(
                {
                    "Nama metode": item_hasil["metode"],
                    "Barang terpilih": ", ".join(names) or "Tidak ada",
                    "Total berat": item_hasil["berat"],
                    "Total profit": item_hasil["profit"],
                    "Sisa kapasitas": item_hasil["sisa"],
                    "Waktu eksekusi (ms)": round(item_hasil["waktu_ms"], 4),
                    "Evaluasi": status_opt,
                }
            )
        df_perbandingan = pd.DataFrame(baris_perbandingan)
        st.dataframe(
            df_perbandingan.style.apply(
                lambda baris: (
                    ["background-color: #DCFCE7; font-weight: 600"] * len(baris)
                    if baris["Nama metode"] == "Dynamic Programming"
                    else [""] * len(baris)
                ),
                axis=1,
            ),
            hide_index=True,
            width="stretch",
        )

        chart = df_perbandingan.set_index("Nama metode")[["Total profit"]]
        st.markdown("**Grafik perbandingan total profit**")
        st.bar_chart(chart, color="#16A34A")

        st.markdown("**Perbandingan Tabel Langkah Ketiga Metode Greedy**")
        daftar_nama_g = ["Greedy by Profit", "Greedy by Density", "Greedy by Weight"]
        tab_g = st.tabs(daftar_nama_g)
        metode_map = {item["metode"]: item for item in perbandingan["hasil"]}
        for tab_ui, nama_g in zip(tab_g, daftar_nama_g):
            with tab_ui:
                langkah_g = metode_map[nama_g]["langkah_greedy"]
                if langkah_g:
                    render_tabel_langkah_greedy(langkah_g, nama_g, perbandingan["kapasitas"])


## Fungsi callback untuk berpindah dari Menu 2 ke Menu 3 sambil memuat 5 barang Natal
def _buka_data_natal_di_tabel():
    muat_preset_data(DATA_NATAL, kapasitas_awal=10)
    pindah_menu(2)
    st.rerun()


## ==================== LANGKAH 8: ROUTER PEMANGGIL MENU AKTIF ====================
if st.session_state.menu_aktif == DAFTAR_MENU[0]:
    tampilkan_menu_materi()
elif st.session_state.menu_aktif == DAFTAR_MENU[1]:
    tampilkan_ui_animasi(on_buka_di_tabel=_buka_data_natal_di_tabel)
else:
    tampilkan_menu_tabel()
