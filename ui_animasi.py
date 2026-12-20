"""Modul khusus UI Animasi Pembelajaran (Belanja Natal) dengan Keranjang Anyaman & Animasi Terbang Masuk Keranjang."""

import json
from typing import Callable

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

## Import modul perhitungan Greedy (dari greedy.py) dan Dynamic Programming (dari knapsack.py)
from greedy import hitung_density, langkah_greedy
from knapsack import hitung_knapsack

## Daftar 5 data barang bertema Belanja Natal (Nama barang, Berat, dan Nilai/Profit)
DATA_NATAL = [
    {"Nama barang": "Kue Kering", "Berat": 2, "Nilai": 12},
    {"Nama barang": "Coca-Cola", "Berat": 3, "Nilai": 14},
    {"Nama barang": "Bolu", "Berat": 4, "Nilai": 21},
    {"Nama barang": "Baju Natal", "Berat": 5, "Nilai": 25},
    {"Nama barang": "Pohon Natal", "Berat": 6, "Nilai": 27},
]


## Langkah 1: Menyiapkan hasil perhitungan Greedy & DP dari Python untuk dikirim ke komponen animasi
def siapkan_data_perhitungan_animasi() -> dict:
    """
    Memanggil perhitungan Greedy dari greedy.py (langkah_greedy & hitung_density)
    serta solusi optimal dari knapsack.py (hitung_knapsack) untuk dikirim ke animasi.
    """
    ## Ubah data barang Natal menjadi list tuple (nama, berat, nilai)
    barang_tuple = [(b["Nama barang"], b["Berat"], b["Nilai"]) for b in DATA_NATAL]
    ## Petakan kode metode animasi ke nama metode Greedy di greedy.py
    peta_metode = {
        "profit": "Greedy by Profit",
        "weight": "Greedy by Weight",
        "density": "Greedy by Density",
    }

    per_kapasitas = {}
    ## Hitung solusi DP dan ketiga metode Greedy untuk setiap kemungkinan kapasitas keranjang (0 s.d. 20 kg)
    for kap in range(0, 21):
        ## Panggil hitung_knapsack dari knapsack.py sebagai acuan solusi optimal
        indeks_opt, tabel_dp = hitung_knapsack(barang_tuple, kap)
        hasil_greedy = {}
        for kunci, nama_metode in peta_metode.items():
            ## Panggil langkah_greedy dari greedy.py untuk memperoleh urutan langkah tiap Greedy
            terpilih_g, daftar_langkah = langkah_greedy(barang_tuple, kap, nama_metode)
            hasil_greedy[kunci] = {
                "finalW": sum(barang_tuple[i][1] for i in terpilih_g),
                "finalP": sum(barang_tuple[i][2] for i in terpilih_g),
                "steps": [
                    {
                        "stepNum": lg["langkah"],
                        "itemId": lg["indeks_awal"],
                        "before": lg["sisa_sebelum"],
                        "fits": lg["muat"],
                        "after": lg["sisa_sesudah"],
                        "cumW": lg["berat_kumulatif"],
                        "cumP": lg["profit_kumulatif"],
                    }
                    for lg in daftar_langkah
                ],
            }

        ## Simpan hasil optimal DP dan hasil ketiga Greedy untuk kapasitas saat ini
        per_kapasitas[str(kap)] = {
            "dp": {
                "profit": tabel_dp[len(barang_tuple)][kap],
                "weight": sum(barang_tuple[i][1] for i in indeks_opt),
                "itemIds": indeks_opt,
            },
            "greedy": hasil_greedy,
        }

    ## Susun metadata kelima barang Natal beserta nilai density dari hitung_density()
    daftar_item = [
        {
            "id": idx,
            "nama": b["Nama barang"],
            "berat": b["Berat"],
            "nilai": b["Nilai"],
            "density": hitung_density(b["Berat"], b["Nilai"]),
        }
        for idx, b in enumerate(DATA_NATAL)
    ]
    return {"items": daftar_item, "byCap": per_kapasitas}


## Langkah 2: Membangun dokumen HTML, CSS, SVG Keranjang, dan JavaScript Animasi Belanja Natal
def bangun_html_animasi_natal(data_perhitungan: dict | None = None) -> str:
    """Mengembalikan dokumen HTML/CSS/JS dengan visual keranjang anyaman asli & animasi item terbang masuk keranjang."""
    ## Ambil data perhitungan dari Python lalu serialisasi menjadi JSON agar dibaca langsung oleh animasi
    if data_perhitungan is None:
        data_perhitungan = siapkan_data_perhitungan_animasi()
    json_perhitungan = json.dumps(data_perhitungan)
    html_template = r"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<style>
  :root {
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
    --amber-bg: #FEF3C7;
    --amber-bd: #F59E0B;
    --amber-tx: #92400E;
    --red-bg: #FEE2E2;
    --red-bd: #EF4444;
    --red-tx: #991B1B;
  }

  * { box-sizing: border-box; }
  html, body {
    margin: 0;
    padding: 0;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    background: transparent;
    color: var(--g-950);
    overflow-x: hidden;
  }

  /* Layer Efek Animasi Item Terbang */
  #fxLayer {
    position: fixed;
    inset: 0;
    pointer-events: none;
    z-index: 9999;
    overflow: hidden;
  }
  .flying-item-sprite {
    position: fixed;
    left: 0;
    top: 0;
    transform: translate(-50%, -50%);
    display: flex;
    flex-direction: column;
    align-items: center;
    pointer-events: none;
    will-change: transform, opacity;
    filter: drop-shadow(0 12px 18px rgba(6, 78, 59, 0.32));
  }
  .flying-item-bubble {
    width: 58px;
    height: 58px;
    border-radius: 16px;
    background: radial-gradient(circle at 30% 30%, #FFFFFF 0%, #DCFCE7 100%);
    border: 2.5px solid #16A34A;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 32px;
  }
  .flying-item-bubble.reject-mode {
    background: radial-gradient(circle at 30% 30%, #FFFFFF 0%, #FEE2E2 100%);
    border-color: #DC2626;
  }
  .flying-item-tag {
    margin-top: 3px;
    background: #064E3B;
    color: #FFFFFF;
    font-size: 11px;
    font-weight: 800;
    padding: 2px 8px;
    border-radius: 999px;
    white-space: nowrap;
  }
  .sparkle-dot {
    position: fixed;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    pointer-events: none;
    animation: sparkleFade 0.55s ease-out forwards;
  }
  @keyframes sparkleFade {
    0% { opacity: 0.95; transform: translate(-50%, -50%) scale(1); }
    100% { opacity: 0; transform: translate(-50%, -50%) scale(0.15) translateY(10px); }
  }
  .float-score {
    position: fixed;
    transform: translate(-50%, -50%);
    font-weight: 900;
    font-size: 15px;
    padding: 3px 10px;
    border-radius: 999px;
    pointer-events: none;
    animation: scoreRise 0.9s cubic-bezier(0.22, 1, 0.36, 1) forwards;
    z-index: 10000;
    white-space: nowrap;
  }
  .float-score.plus {
    background: #15803D;
    color: #FFFFFF;
    border: 1.5px solid #BBF7D0;
    box-shadow: 0 4px 12px rgba(21, 128, 61, 0.35);
  }
  .float-score.nope {
    background: #B91C1C;
    color: #FFFFFF;
    border: 1.5px solid #FECACA;
    box-shadow: 0 4px 12px rgba(185, 28, 28, 0.32);
  }
  @keyframes scoreRise {
    0% { opacity: 0; transform: translate(-50%, 0) scale(0.7); }
    25% { opacity: 1; transform: translate(-50%, -16px) scale(1.08); }
    100% { opacity: 0; transform: translate(-50%, -44px) scale(0.95); }
  }

  .xmas-wrap {
    width: 100%;
    display: flex;
    flex-direction: column;
    gap: 14px;
    padding: 2px 0 12px;
  }

  /* Banner Hijau Dinamis Bertema Natal */
  .festive-banner {
    position: relative;
    overflow: hidden;
    width: 100%;
    background: linear-gradient(125deg, #064E3B 0%, #15803D 48%, #059669 100%);
    background-size: 200% 200%;
    animation: emeraldFlow 8s ease infinite;
    color: #FFFFFF;
    border-radius: 16px;
    padding: 16px 22px;
    box-shadow: 0 8px 24px rgba(6, 78, 59, 0.2);
  }
  @keyframes emeraldFlow {
    0% { background-position: 0% 50%; }
    50% { background-position: 100% 50%; }
    100% { background-position: 0% 50%; }
  }
  .snow-layer {
    position: absolute;
    inset: 0;
    pointer-events: none;
    background-image:
      radial-gradient(circle at 10% 24%, rgba(255,255,255,0.42) 2px, transparent 3px),
      radial-gradient(circle at 28% 68%, rgba(187,247,208,0.38) 2.5px, transparent 3.5px),
      radial-gradient(circle at 52% 22%, rgba(255,255,255,0.36) 2px, transparent 3px),
      radial-gradient(circle at 74% 74%, rgba(187,247,208,0.35) 2.5px, transparent 3.5px),
      radial-gradient(circle at 90% 28%, rgba(255,255,255,0.45) 2px, transparent 3px);
    animation: snowFloat 6s ease-in-out infinite alternate;
  }
  @keyframes snowFloat {
    0% { transform: translateY(-5px); }
    100% { transform: translateY(6px); }
  }
  .festive-top { position: relative; z-index: 1; }
  .festive-badge {
    display: inline-block;
    background: rgba(220, 252, 231, 0.2);
    border: 1px solid rgba(187, 247, 208, 0.45);
    color: #DCFCE7;
    padding: 4px 12px;
    border-radius: 999px;
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.07em;
    text-transform: uppercase;
    margin-bottom: 6px;
  }
  .festive-title {
    margin: 0;
    font-size: 21px;
    font-weight: 800;
    color: #FFFFFF;
  }
  .festive-sub {
    margin: 5px 0 0;
    font-size: 13.5px;
    color: rgba(240, 253, 244, 0.94);
    line-height: 1.5;
    max-width: 100%;
  }

  /* Panel Kartu Dinamis */
  .panel {
    background: #FFFFFF;
    border: 1.5px solid var(--g-200);
    border-radius: 16px;
    padding: 16px 20px;
    box-shadow: 0 4px 16px rgba(21, 128, 61, 0.06);
  }
  .panel-header {
    display: flex;
    flex-wrap: wrap;
    justify-content: space-between;
    align-items: center;
    gap: 10px;
    margin-bottom: 10px;
  }
  .panel-title {
    margin: 0;
    font-size: 17px;
    font-weight: 800;
    color: var(--g-900);
  }
  .panel-desc {
    margin: 3px 0 0;
    font-size: 13px;
    color: var(--muted);
  }

  /* Tombol Skenario Kapasitas Merata Se-layar */
  .scenario-row {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(185px, 1fr));
    gap: 9px;
    margin-bottom: 12px;
  }
  .preset-btn {
    cursor: pointer;
    border: 1.5px solid var(--g-200);
    background: var(--g-50);
    color: var(--g-900);
    border-radius: 11px;
    padding: 9px 13px;
    font-size: 12.5px;
    font-weight: 700;
    transition: all 0.2s ease;
    text-align: left;
  }
  .preset-btn:hover {
    border-color: var(--g-600);
    background: var(--g-100);
    transform: translateY(-2px);
  }
  .preset-btn.active {
    background: linear-gradient(135deg, #15803D 0%, #16A34A 100%);
    color: #FFFFFF;
    border-color: #15803D;
    box-shadow: 0 5px 14px rgba(22, 163, 74, 0.28);
  }
  .preset-btn small {
    display: block;
    font-size: 11px;
    opacity: 0.9;
    font-weight: 500;
    margin-top: 2px;
  }

  .cap-slider-box {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 14px;
    padding: 10px 15px;
    background: var(--g-50);
    border: 1px solid var(--g-200);
    border-radius: 12px;
  }
  .cap-slider-box label {
    font-size: 13.5px;
    font-weight: 700;
    color: var(--g-900);
  }
  .cap-slider-box input[type="range"] {
    flex: 1;
    min-width: 170px;
    accent-color: #16A34A;
    cursor: pointer;
  }
  .cap-pill {
    background: linear-gradient(135deg, #15803D, #16A34A);
    color: #FFFFFF;
    font-weight: 800;
    padding: 5px 14px;
    border-radius: 999px;
    font-size: 13.5px;
  }

  /* Rak Katalog 5 Barang Natal */
  .shelf-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 10px;
    margin-top: 10px;
  }
  .item-chip-card {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 10px 12px;
    border-radius: 12px;
    border: 1px solid var(--g-200);
    background: linear-gradient(180deg, #FFFFFF 0%, #F0FDF4 100%);
  }
  .item-emoji {
    font-size: 30px;
    width: 48px;
    height: 48px;
    border-radius: 13px;
    background: var(--g-100);
    border: 1.5px solid #86EFAC;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }
  .item-meta-name { font-weight: 800; font-size: 13.5px; color: var(--g-950); }
  .item-meta-stats { font-size: 12px; color: var(--muted); margin-top: 2px; }
  .density-tag {
    display: inline-block;
    margin-top: 4px;
    padding: 2px 8px;
    border-radius: 99px;
    background: var(--g-100);
    color: var(--g-800);
    font-size: 11px;
    font-weight: 700;
  }

  /* ==================== KERANJANG ANYAMAN ROTAN ASLI ==================== */
  .real-basket-wrap {
    position: relative;
    width: 100%;
    padding-top: 4px;
    transition: transform 0.25s ease;
  }
  .real-basket-wrap.catch-bounce {
    animation: basketCatch 0.48s cubic-bezier(0.22, 1, 0.36, 1);
  }
  .real-basket-wrap.reject-wobble {
    animation: basketReject 0.46s ease;
  }
  @keyframes basketCatch {
    0%   { transform: scale(1) translateY(0); }
    35%  { transform: scale(1.035, 0.94) translateY(5px); }
    70%  { transform: scale(0.985, 1.02) translateY(-2px); }
    100% { transform: scale(1) translateY(0); }
  }
  @keyframes basketReject {
    0%, 100% { transform: translateX(0) rotate(0); }
    20% { transform: translateX(-7px) rotate(-1.5deg); }
    45% { transform: translateX(7px) rotate(1.5deg); }
    70% { transform: translateX(-4px) rotate(-0.8deg); }
  }

  .basket-handle-svg {
    display: block;
    width: 82%;
    height: 54px;
    margin: 0 auto -10px;
    position: relative;
    z-index: 1;
    overflow: visible;
  }
  .basket-handle-svg.big {
    height: 68px;
    width: 78%;
    margin: 0 auto -12px;
  }

  /* Mulut & Rongga Dalam Keranjang */
  .basket-cavity {
    position: relative;
    z-index: 2;
    margin: 0 6px;
    background: radial-gradient(ellipse at 50% 25%, #78350F 0%, #451A03 88%);
    border-top: 7px solid #B45309;
    border-left: 6px solid #92400E;
    border-right: 6px solid #92400E;
    border-radius: 22px 22px 6px 6px;
    min-height: 76px;
    padding: 10px 10px 16px;
    box-shadow: inset 0 8px 16px rgba(0, 0, 0, 0.48);
    display: flex;
    flex-wrap: wrap;
    align-items: flex-end;
    justify-content: center;
    gap: 7px;
  }
  .basket-cavity.big {
    min-height: 112px;
    padding: 14px 12px 20px;
    gap: 9px;
  }
  /* Kepang bibir atas keranjang */
  .basket-cavity::before {
    content: "";
    position: absolute;
    top: -7px;
    left: -4px;
    right: -4px;
    height: 8px;
    border-radius: 99px;
    background: repeating-linear-gradient(
      115deg,
      #F59E0B 0px,
      #F59E0B 9px,
      #B45309 9px,
      #B45309 18px
    );
    box-shadow: 0 2px 4px rgba(0,0,0,0.28);
  }

  /* Barang fisik yang duduk di dalam rongga keranjang */
  .grocery-piece {
    position: relative;
    display: inline-flex;
    flex-direction: column;
    align-items: center;
    background: linear-gradient(180deg, #FFFFFF 0%, #FEFCE8 100%);
    border: 2px solid #F59E0B;
    border-radius: 13px;
    padding: 4px 8px 3px;
    box-shadow: 0 5px 10px rgba(0, 0, 0, 0.35);
    animation: settleInBasket 0.38s cubic-bezier(0.22, 1, 0.36, 1);
    transform-origin: bottom center;
  }
  .grocery-piece:nth-child(odd) { transform: rotate(-2.5deg); }
  .grocery-piece:nth-child(even) { transform: rotate(2.5deg); }
  .grocery-piece.removable {
    cursor: pointer;
    transition: transform 0.16s ease, border-color 0.16s ease;
  }
  .grocery-piece.removable:hover {
    transform: translateY(-5px) scale(1.06) !important;
    border-color: #DC2626;
  }
  .grocery-piece .g-ico {
    font-size: 24px;
    line-height: 1.1;
  }
  .basket-cavity.big .grocery-piece .g-ico {
    font-size: 30px;
  }
  .grocery-piece .g-lbl {
    font-size: 10.5px;
    font-weight: 800;
    color: #451A03;
    white-space: nowrap;
  }
  .grocery-piece .g-rm {
    position: absolute;
    top: -6px;
    right: -6px;
    width: 17px;
    height: 17px;
    border-radius: 50%;
    background: #DC2626;
    color: #FFFFFF;
    font-size: 10px;
    font-weight: 900;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 4px rgba(0,0,0,0.3);
  }
  @keyframes settleInBasket {
    0% { opacity: 0; transform: translateY(-22px) scale(0.65); }
    65% { opacity: 1; transform: translateY(3px) scale(1.08); }
    100% { opacity: 1; transform: translateY(0) scale(1); }
  }
  .cavity-empty-text {
    color: rgba(254, 243, 199, 0.78);
    font-size: 12px;
    font-style: italic;
    text-align: center;
    padding: 12px 6px;
  }

  /* Badan Depan Anyaman Keranjang (Trapesium Rotan) */
  .basket-woven-front {
    position: relative;
    z-index: 3;
    margin-top: -9px;
    width: 100%;
    height: 58px;
    display: block;
    filter: drop-shadow(0 7px 12px rgba(120, 53, 15, 0.24));
  }
  .basket-woven-front.big {
    height: 74px;
  }
  .basket-front-badge {
    position: absolute;
    z-index: 4;
    bottom: 14px;
    left: 50%;
    transform: translateX(-50%);
    background: rgba(6, 78, 59, 0.92);
    border: 1.5px solid #FCD34D;
    color: #FEF3C7;
    font-size: 11px;
    font-weight: 800;
    padding: 2px 11px;
    border-radius: 999px;
    white-space: nowrap;
    box-shadow: 0 2px 6px rgba(0,0,0,0.28);
  }

  /* Kontrol Pemutar Animasi Greedy */
  .anim-controls {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 9px;
    margin: 10px 0 14px;
    padding: 10px 14px;
    background: var(--g-50);
    border-radius: 12px;
    border: 1px solid var(--g-200);
  }
  .ctrl-btn {
    cursor: pointer;
    border: 1.5px solid #86EFAC;
    background: #FFFFFF;
    color: var(--g-800);
    font-weight: 700;
    font-size: 13px;
    padding: 8px 14px;
    border-radius: 10px;
    transition: all 0.18s ease;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }
  .ctrl-btn:hover:not(:disabled) {
    border-color: var(--g-600);
    background: var(--g-100);
    transform: translateY(-1px);
  }
  .ctrl-btn:disabled { opacity: 0.45; cursor: not-allowed; }
  .ctrl-btn.primary {
    background: linear-gradient(135deg, #15803D 0%, #16A34A 100%);
    border-color: #15803D;
    color: #FFFFFF;
    box-shadow: 0 4px 12px rgba(22, 163, 74, 0.28);
  }
  .ctrl-btn.primary:hover:not(:disabled) {
    background: linear-gradient(135deg, #166534 0%, #15803D 100%);
    color: #FFFFFF;
  }
  .speed-select {
    padding: 7px 10px;
    border-radius: 9px;
    border: 1.5px solid #86EFAC;
    font-size: 12.5px;
    font-weight: 600;
    color: var(--g-900);
    background: #FFFFFF;
  }
  .step-indicator {
    margin-left: auto;
    font-size: 12.5px;
    font-weight: 800;
    color: var(--g-800);
    background: var(--g-100);
    border: 1px solid #86EFAC;
    padding: 5px 13px;
    border-radius: 999px;
  }

  /* 3 Panggung Keranjang Greedy */
  .greedy-stage-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(295px, 1fr));
    gap: 14px;
  }
  .greedy-card {
    border: 1.5px solid var(--g-200);
    border-radius: 15px;
    padding: 14px;
    background: #FFFFFF;
    display: flex;
    flex-direction: column;
    gap: 9px;
    transition: all 0.25s ease;
  }
  .greedy-card.finished-optimal {
    border: 2px solid #16A34A;
    background: linear-gradient(180deg, #FFFFFF 0%, #F0FDF4 100%);
    box-shadow: 0 8px 22px rgba(22, 163, 74, 0.18);
  }
  .greedy-card.finished-suboptimal {
    border: 2px solid #F59E0B;
    box-shadow: 0 6px 18px rgba(245, 158, 11, 0.14);
  }
  .greedy-head {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 8px;
  }
  .greedy-name { font-size: 15px; font-weight: 800; color: var(--g-900); margin: 0; }
  .greedy-rule { font-size: 11.5px; color: var(--muted); margin-top: 2px; }

  .queue-strip {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
    padding: 8px;
    background: var(--g-50);
    border: 1px dashed #86EFAC;
    border-radius: 10px;
  }
  .q-token {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 4px 8px;
    border-radius: 8px;
    font-size: 11.5px;
    font-weight: 600;
    background: #FFFFFF;
    border: 1px solid var(--g-200);
    color: var(--g-950);
    transition: all 0.25s ease;
  }
  .q-token.inspecting {
    background: #FEF3C7;
    border-color: #F59E0B;
    transform: scale(1.07);
    box-shadow: 0 3px 10px rgba(245, 158, 11, 0.3);
  }
  .q-token.picked {
    background: var(--g-100);
    border-color: var(--g-500);
    color: var(--g-800);
  }
  .q-token.skipped {
    background: var(--red-bg);
    border-color: #FCA5A5;
    color: var(--red-tx);
    text-decoration: line-through;
    opacity: 0.8;
  }

  .step-caption-bar {
    min-height: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 9px;
    background: var(--g-50);
    border: 1px solid var(--g-200);
    padding: 5px 9px;
    font-size: 12px;
    color: var(--g-900);
    font-weight: 600;
    text-align: center;
  }

  .progress-wrap { display: flex; flex-direction: column; gap: 4px; }
  .progress-labels {
    display: flex;
    justify-content: space-between;
    font-size: 12px;
    font-weight: 700;
    color: var(--g-900);
  }
  .progress-track {
    height: 9px;
    background: #DCFCE7;
    border-radius: 99px;
    overflow: hidden;
  }
  .progress-fill {
    height: 100%;
    background: linear-gradient(90deg, #22C55E, #15803D);
    border-radius: 99px;
    transition: width 0.35s ease;
  }

  .verdict-badge {
    padding: 9px 11px;
    border-radius: 10px;
    font-size: 12.5px;
    font-weight: 700;
    line-height: 1.4;
  }
  .verdict-wait { background: var(--g-50); color: var(--muted); border: 1px solid var(--g-200); }
  .verdict-opt  { background: var(--g-100); color: var(--g-950); border: 1.5px solid #16A34A; }
  .verdict-sub  { background: var(--amber-bg); color: var(--amber-tx); border: 1.5px solid var(--amber-bd); }

  .optimal-ref-box {
    margin-top: 12px;
    padding: 12px 16px;
    border-radius: 12px;
    background: linear-gradient(90deg, #DCFCE7 0%, #ECFDF5 100%);
    border: 1.5px solid #4ADE80;
  }
  .optimal-ref-title { font-size: 13.5px; font-weight: 800; color: var(--g-950); }
  .optimal-ref-detail { font-size: 13px; color: var(--g-800); margin-top: 2px; }

  /* BAGIAN 2: Mode Belanja Mandiri Pilih Item */
  .picker-layout {
    display: grid;
    grid-template-columns: 1.15fr 1fr;
    gap: 18px;
    margin-top: 10px;
    align-items: start;
  }
  @media (max-width: 860px) {
    .picker-layout { grid-template-columns: 1fr; }
  }
  .shop-cards-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(205px, 1fr));
    gap: 10px;
  }
  .pick-card {
    cursor: pointer;
    user-select: none;
    border: 2px solid var(--g-200);
    border-radius: 14px;
    padding: 12px;
    background: #FFFFFF;
    transition: all 0.2s cubic-bezier(0.22, 1, 0.36, 1);
    display: flex;
    align-items: center;
    gap: 11px;
  }
  .pick-card:hover {
    border-color: #16A34A;
    transform: translateY(-3px);
    box-shadow: 0 6px 16px rgba(22, 163, 74, 0.15);
  }
  .pick-card.selected {
    border-color: #15803D;
    background: linear-gradient(135deg, #F0FDF4 0%, #DCFCE7 100%);
    box-shadow: 0 4px 12px rgba(21, 128, 61, 0.16);
  }
  .pick-card.selected .item-emoji {
    opacity: 0.55;
    transform: scale(0.92);
  }
  .pick-action-pill {
    margin-left: auto;
    padding: 4px 9px;
    border-radius: 99px;
    font-size: 11px;
    font-weight: 800;
    border: 1.5px solid #86EFAC;
    background: #F0FDF4;
    color: #15803D;
    white-space: nowrap;
  }
  .pick-card.selected .pick-action-pill {
    background: #15803D;
    border-color: #15803D;
    color: #FFFFFF;
  }

  .user-basket-panel {
    border: 2px solid var(--g-200);
    border-radius: 16px;
    padding: 16px;
    background: linear-gradient(180deg, #FFFFFF 0%, #F0FDF4 100%);
    display: flex;
    flex-direction: column;
    gap: 12px;
    transition: all 0.25s ease;
  }
  .user-basket-panel.overweight {
    border-color: var(--red-bd);
    background: linear-gradient(180deg, #FFFFFF 0%, #FEF2F2 100%);
  }
  .user-basket-panel.is-optimal {
    border-color: #16A34A;
    background: linear-gradient(180deg, #F0FDF4 0%, #DCFCE7 100%);
    box-shadow: 0 8px 24px rgba(22, 163, 74, 0.22);
  }

  .user-stats-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 8px;
  }
  .mini-stat {
    background: #FFFFFF;
    border: 1px solid var(--g-200);
    border-radius: 10px;
    padding: 8px 10px;
    text-align: center;
  }
  .mini-stat-label { font-size: 11px; color: var(--muted); font-weight: 600; }
  .mini-stat-val { font-size: 17px; font-weight: 800; color: var(--g-900); margin-top: 2px; }

  .user-status-banner {
    padding: 11px 14px;
    border-radius: 11px;
    font-size: 13px;
    line-height: 1.5;
    font-weight: 600;
  }
  .status-empty { background: #FFFFFF; border: 1px solid var(--g-200); color: var(--g-900); }
  .status-over  { background: var(--red-bg); border: 1.5px solid var(--red-bd); color: var(--red-tx); }
  .status-sub   { background: var(--amber-bg); border: 1.5px solid var(--amber-bd); color: var(--amber-tx); }
  .status-opt   { background: var(--g-100); border: 2px solid #16A34A; color: var(--g-950); }

  .helper-btn-row { display: flex; flex-wrap: wrap; gap: 8px; }
</style>
</head>
<body>

<!-- Definisi Pola SVG Anyaman Rotan Sekali untuk Seluruh Keranjang -->
<svg width="0" height="0" style="position:absolute;">
  <defs>
    <linearGradient id="rattanHandleGrad" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#92400E" />
      <stop offset="30%" stop-color="#D97706" />
      <stop offset="50%" stop-color="#F59E0B" />
      <stop offset="70%" stop-color="#D97706" />
      <stop offset="100%" stop-color="#78350F" />
    </linearGradient>
    <pattern id="wickerPattern" width="24" height="20" patternUnits="userSpaceOnUse">
      <rect width="24" height="20" fill="#B45309" />
      <!-- Anyaman horizontal & vertikal bergantian -->
      <rect x="0" y="1" width="11" height="8" rx="2" fill="#F59E0B" />
      <rect x="12" y="1" width="11" height="8" rx="2" fill="#D97706" />
      <rect x="6" y="11" width="11" height="8" rx="2" fill="#F59E0B" />
      <rect x="18" y="11" width="6" height="8" rx="1.5" fill="#D97706" />
      <rect x="0" y="11" width="5" height="8" rx="1.5" fill="#D97706" />
      <line x1="0" y1="10" x2="24" y2="10" stroke="#78350F" stroke-width="1.4" />
      <line x1="12" y1="0" x2="12" y2="10" stroke="#78350F" stroke-width="1.3" />
      <line x1="6" y1="10" x2="6" y2="20" stroke="#78350F" stroke-width="1.3" />
      <line x1="18" y1="10" x2="18" y2="20" stroke="#78350F" stroke-width="1.3" />
    </pattern>
  </defs>
</svg>

<div id="fxLayer"></div>

<div class="xmas-wrap" id="appRoot">
  <div class="festive-banner">
    <div class="snow-layer"></div>
    <div class="festive-top">
      <span class="festive-badge">🎄 Simulasi Interaktif • Keranjang Anyaman & Belanjaan Natal</span>
      <h2 class="festive-title">Animasi Pembelajaran Greedy Knapsack (Optimal vs Tidak Optimal)</h2>
      <p class="festive-sub">
        Coba pilih sendiri belanjaan Natal (<b>Kue Kering, Coca-Cola, Bolu, Baju Natal, dan Pohon Natal</b>)
        agar terbang masuk ke keranjang anyamanmu, lalu bandingkan dengan animasi ketiga keranjang strategi <b>Greedy Knapsack</b> di bawahnya!
      </p>
    </div>
  </div>

  <!-- Pengaturan Skenario & Rak 5 Belanjaan Natal -->
  <div class="panel">
    <div class="panel-header">
      <div>
        <h3 class="panel-title">🎁 Pilih Skenario Kapasitas Keranjang Natal</h3>
        <p class="panel-desc">Klik skenario di bawah untuk mengamati kasus ketika Greedy Tidak Optimal maupun ketika Greedy Optimal.</p>
      </div>
    </div>

    <div class="scenario-row" id="scenarioButtons"></div>

    <div class="cap-slider-box">
      <label for="capRange">🧺 Geser Kapasitas Maksimum Keranjang:</label>
      <input type="range" id="capRange" min="2" max="20" step="1" value="10" />
      <span class="cap-pill" id="capDisplay">10 kg</span>
    </div>

    <div class="shelf-grid" id="catalogShelf"></div>
  </div>

  <!-- BAGIAN 1: Pilih Sendiri Belanjaan Natal & Cek Keoptimalan -->
  <div class="panel">
    <div class="panel-header">
      <div>
        <h3 class="panel-title">🛒 Pilih Sendiri Item Belanjaanmu — Klik Barang untuk Terbang Masuk Keranjang!</h3>
        <p class="panel-desc">
          Klik item di rak kiri untuk menerbangkannya masuk ke dalam keranjang anyaman Natal, atau klik barang di dalam keranjang untuk mengeluarkannya.
        </p>
      </div>
    </div>

    <div class="picker-layout">
      <div>
        <div style="font-size:13px;font-weight:800;color:#064E3B;margin-bottom:8px;">
          🎁 Rak Belanjaan Natal (Klik item untuk masukkan / keluarkan):
        </div>
        <div class="shop-cards-grid" id="interactiveShelf"></div>
      </div>

      <div class="user-basket-panel" id="userBasketPanel">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span style="font-size:15.5px;font-weight:800;color:#064E3B;">🧺 Keranjang Anyaman Natalmu</span>
          <span id="userCapBadge" style="font-size:12px;font-weight:800;color:#166534;background:#DCFCE7;border:1px solid #86EFAC;padding:3px 10px;border-radius:99px;"></span>
        </div>

        <!-- Visual Keranjang Anyaman Rotan Besar -->
        <div id="userRealBasketMount"></div>

        <div class="progress-wrap">
          <div class="progress-labels">
            <span>Pemakaian Kapasitas Keranjang</span>
            <span id="userWeightText">0 / 10 kg</span>
          </div>
          <div class="progress-track">
            <div class="progress-fill" id="userWeightBar" style="width: 0%;"></div>
          </div>
        </div>

        <div class="user-stats-grid">
          <div class="mini-stat">
            <div class="mini-stat-label">Total Berat</div>
            <div class="mini-stat-val" id="uStatWeight">0 kg</div>
          </div>
          <div class="mini-stat">
            <div class="mini-stat-label">Nilai Pilihanmu</div>
            <div class="mini-stat-val" id="uStatProfit">0</div>
          </div>
          <div class="mini-stat">
            <div class="mini-stat-label">Target Optimal (DP)</div>
            <div class="mini-stat-val" id="uStatOptimal" style="color:#15803D;">51</div>
          </div>
        </div>

        <div class="user-status-banner status-empty" id="userStatusBanner"></div>

        <div class="helper-btn-row">
          <button class="ctrl-btn" id="btnClearUser">🗑️ Kosongkan Keranjang</button>
          <button class="ctrl-btn" id="btnHintUser">💡 Beri Petunjuk</button>
          <button class="ctrl-btn primary" id="btnAutoOptimal">✨ Terbangkan Pilihan Optimal</button>
        </div>
      </div>
    </div>
  </div>

  <!-- BAGIAN 2: Animasi Semua Metode Greedy (3 Keranjang Natal) -->
  <div class="panel">
    <div class="panel-header">
      <div>
        <h3 class="panel-title">🎬 Panggung Animasi Semua Metode Greedy Knapsack</h3>
        <p class="panel-desc">
          Tekan <b>Putar Animasi</b> atau <b>Langkah Berikutnya</b> untuk melihat barang meluncur masuk ke ketiga keranjang anyaman Greedy (atau memantul jika tidak muat).
        </p>
      </div>
    </div>

    <div class="anim-controls">
      <button class="ctrl-btn primary" id="btnPlay">▶ Putar Animasi Semua Greedy</button>
      <button class="ctrl-btn" id="btnStep">⏭ Langkah Berikutnya</button>
      <button class="ctrl-btn" id="btnFinish">⏩ Hasil Akhir</button>
      <button class="ctrl-btn" id="btnResetAnim">🔄 Ulangi</button>
      <label style="font-size:12.5px;font-weight:700;color:#166534;margin-left:4px;">Kecepatan:</label>
      <select class="speed-select" id="speedSelect">
        <option value="1600">Santai (1.6 dtk)</option>
        <option value="1100" selected>Normal (1.1 dtk)</option>
        <option value="700">Cepat (0.7 dtk)</option>
      </select>
      <span class="step-indicator" id="stepCounter">Siap Diputar (Langkah 0 / 5)</span>
    </div>

    <div class="greedy-stage-grid" id="greedyStage"></div>

    <div class="optimal-ref-box" id="optimalRefBox"></div>
  </div>
</div>

<script>
  // ## Langkah JS 1: Terima hasil perhitungan JSON yang disuplai langsung dari Python (greedy.py & knapsack.py)
  const PYTHON_DATA = __DATA_PERHITUNGAN_PYTHON__;
  const EMOJI_MAP = ["🍪", "🥤", "🍰", "🧥", "🎄"];
  const ITEMS = PYTHON_DATA.items.map((item, idx) => ({
    ...item,
    emoji: EMOJI_MAP[idx] || "🎁"
  }));

  // ## Langkah JS 2: Daftar preset skenario kapasitas keranjang (kasus Greedy Tidak Optimal & Optimal)
  const SCENARIOS = [
    { cap: 10, judul: "Kapasitas 10 kg", sub: "Semua Greedy Tidak Optimal" },
    { cap: 11, judul: "Kapasitas 11 kg", sub: "Greedy Density Optimal" },
    { cap: 9,  judul: "Kapasitas 9 kg",  sub: "Greedy Weight & Density Optimal" },
    { cap: 18, judul: "Kapasitas 18 kg", sub: "Greedy Profit Optimal" },
    { cap: 20, judul: "Kapasitas 20 kg", sub: "Semua Greedy Optimal" }
  ];

  const GREEDY_METHODS = [
    { key: "profit",  nama: "Greedy by Profit",  aturan: "Urut Nilai terbesar → terkecil" },
    { key: "weight",  nama: "Greedy by Weight",  aturan: "Urut Berat terkecil → terbesar" },
    { key: "density", nama: "Greedy by Density", aturan: "Urut Rasio Nilai/Berat terbesar" }
  ];

  let capacity = 10;
  let currentStep = 0;
  let animTimer = null;
  let autoOptimalTimers = [];
  let userSelected = new Set();

  function clearAutoOptimalTimers() {
    autoOptimalTimers.forEach(t => clearTimeout(t));
    autoOptimalTimers = [];
  }
  let inFlightUserIds = new Set();
  let inFlightGreedyKeys = new Set();
  let showHint = false;

  // ## Langkah JS 3: Fungsi perakit visual SVG Keranjang Anyaman Rotan Asli (gagang, pita holly, rongga dalam, anyaman depan)
  function buildWovenBasketHTML({ wrapId, cavityId, isBig, badgeText, innerHtml }) {
    return `
      <div class="real-basket-wrap" id="${wrapId}">
        <!-- Gagang Melengkung Rotan + Pita & Daun Holly Natal -->
        <svg class="basket-handle-svg ${isBig ? "big" : ""}" viewBox="0 0 260 66" preserveAspectRatio="none">
          <path d="M 18 62 C 18 6, 242 6, 242 62" fill="none" stroke="#78350F" stroke-width="13" stroke-linecap="round"/>
          <path d="M 18 62 C 18 6, 242 6, 242 62" fill="none" stroke="url(#rattanHandleGrad)" stroke-width="9" stroke-linecap="round"/>
          <path d="M 22 60 C 24 12, 236 12, 238 60" fill="none" stroke="#FDE68A" stroke-width="1.6" stroke-dasharray="6 5" opacity="0.85"/>
          <!-- Simpul Pengikat Gagang -->
          <rect x="10" y="52" width="16" height="10" rx="4" fill="#92400E" stroke="#F59E0B" stroke-width="1.5"/>
          <rect x="234" y="52" width="16" height="10" rx="4" fill="#92400E" stroke="#F59E0B" stroke-width="1.5"/>
          <!-- Hiasan Daun Holly & Pita Natal di Puncak Gagang -->
          <g transform="translate(130, 14)">
            <ellipse cx="-12" cy="2" rx="11" ry="5.5" transform="rotate(-22 -12 2)" fill="#15803D" stroke="#052E16" stroke-width="1.2"/>
            <ellipse cx="12" cy="2" rx="11" ry="5.5" transform="rotate(22 12 2)" fill="#16A34A" stroke="#052E16" stroke-width="1.2"/>
            <path d="M -3 3 L -11 15 L -4 13 L -1 4 Z" fill="#DC2626"/>
            <path d="M 3 3 L 11 15 L 4 13 L 1 4 Z" fill="#B91C1C"/>
            <circle cx="-4" cy="1" r="3.6" fill="#DC2626" stroke="#FFFFFF" stroke-width="0.8"/>
            <circle cx="4" cy="1" r="3.6" fill="#EF4444" stroke="#FFFFFF" stroke-width="0.8"/>
            <circle cx="0" cy="-3" r="3.8" fill="#B91C1C" stroke="#FFFFFF" stroke-width="0.8"/>
          </g>
        </svg>

        <!-- Rongga Mulut Keranjang (Tempat Barang Duduk di Dalam) -->
        <div class="basket-cavity ${isBig ? "big" : ""}" id="${cavityId}">
          ${innerHtml}
        </div>

        <!-- Dinding Depan Anyaman Rotan Berbentuk Trapesium Keranjang -->
        <svg class="basket-woven-front ${isBig ? "big" : ""}" viewBox="0 0 320 74" preserveAspectRatio="none">
          <path d="M 4 2 L 316 2 L 290 64 Q 285 72 272 72 L 48 72 Q 35 72 30 64 Z"
                fill="url(#wickerPattern)" stroke="#78350F" stroke-width="3.5"/>
          <!-- Lis Kepang Atas & Bawah Keranjang -->
          <rect x="2" y="0" width="316" height="9" rx="4.5" fill="#92400E" stroke="#F59E0B" stroke-width="1.4"/>
          <rect x="33" y="64" width="254" height="8" rx="4" fill="#78350F" stroke="#D97706" stroke-width="1.2"/>
        </svg>
        <div class="basket-front-badge">${badgeText}</div>
      </div>
    `;
  }

  // ## Langkah JS 4: Mesin utama animasi barang terbang membentuk kurva parabola masuk/memantul dari keranjang
  function flyItemArc({ item, fromEl, toEl, mode = "in", duration = 560, onArrive }) {
    if (!fromEl || !toEl) {
      if (onArrive) onArrive();
      return;
    }
    const rFrom = fromEl.getBoundingClientRect();
    const rTo = toEl.getBoundingClientRect();
    const startX = rFrom.left + rFrom.width / 2;
    const startY = rFrom.top + rFrom.height / 2;
    const endX = rTo.left + rTo.width / 2;
    const endY = rTo.top + Math.min(48, rTo.height * 0.45);

    const fxLayer = document.getElementById("fxLayer");
    const sprite = document.createElement("div");
    sprite.className = "flying-item-sprite";
    sprite.style.transform = `translate(${startX}px, ${startY}px) translate(-50%, -50%) scale(0.9)`;
    sprite.innerHTML = `
      <div class="flying-item-bubble ${mode === "reject" ? "reject-mode" : ""}">${item.emoji}</div>
      <div class="flying-item-tag">${item.nama} (${item.berat}kg)</div>
    `;
    fxLayer.appendChild(sprite);

    const dist = Math.hypot(endX - startX, endY - startY);
    const arcLift = Math.max(85, Math.min(180, dist * 0.34));
    const startTime = performance.now();
    let lastSparkle = 0;

    function spawnSparkle(x, y, color) {
      const dot = document.createElement("div");
      dot.className = "sparkle-dot";
      dot.style.left = (x + (Math.random() - 0.5) * 18) + "px";
      dot.style.top = (y + (Math.random() - 0.5) * 18) + "px";
      dot.style.background = color;
      fxLayer.appendChild(dot);
      setTimeout(() => dot.remove(), 560);
    }

    function spawnScorePopup(x, y, text, cls) {
      const pop = document.createElement("div");
      pop.className = "float-score " + cls;
      pop.style.left = x + "px";
      pop.style.top = y + "px";
      pop.textContent = text;
      fxLayer.appendChild(pop);
      setTimeout(() => pop.remove(), 920);
    }

    function step(now) {
      const rawT = Math.min(1, (now - startTime) / duration);
      let x, y, scale, rot, opacity = 1;

      if (mode === "reject") {
        // Terbang ke bibir keranjang (0..0.68), lalu memantul keluar ke samping (0.68..1)
        if (rawT < 0.68) {
          const t = rawT / 0.68;
          const ease = 1 - Math.pow(1 - t, 2);
          x = startX + (endX - startX) * ease;
          y = startY + (endY - startY) * (t * t) - arcLift * 0.7 * 4 * t * (1 - t);
          scale = 0.92 + 0.22 * Math.sin(Math.PI * t);
          rot = 14 * t;
        } else {
          const t2 = (rawT - 0.68) / 0.32;
          x = endX + 58 * t2;
          y = endY - 38 * Math.sin(Math.PI * t2) + 22 * t2;
          scale = 1 - 0.35 * t2;
          rot = 14 + 55 * t2;
          opacity = 1 - 0.85 * t2;
        }
      } else {
        // Kurva parabolik mulus melayang tinggi melewati gagang keranjang lalu terjun masuk
        const easeX = rawT < 0.5 ? 2 * rawT * rawT : 1 - Math.pow(-2 * rawT + 2, 2) / 2;
        const easeY = rawT * rawT;
        x = startX + (endX - startX) * easeX;
        y = startY + (endY - startY) * easeY - arcLift * 4 * rawT * (1 - rawT);
        scale = 0.9 + 0.34 * Math.sin(Math.PI * rawT);
        rot = (mode === "out" ? -1 : 1) * Math.sin(rawT * Math.PI * 1.5) * 14;
      }

      sprite.style.transform = `translate(${x}px, ${y}px) translate(-50%, -50%) scale(${scale}) rotate(${rot}deg)`;
      sprite.style.opacity = String(opacity);

      if (now - lastSparkle > 48 && rawT < 0.92) {
        lastSparkle = now;
        spawnSparkle(x, y, mode === "reject" ? "#EF4444" : (Math.random() > 0.5 ? "#22C55E" : "#F59E0B"));
      }

      if (rawT < 1) {
        requestAnimationFrame(step);
      } else {
        sprite.remove();
        if (mode === "in") {
          for (let k = 0; k < 7; k++) spawnSparkle(endX, endY, k % 2 === 0 ? "#16A34A" : "#F59E0B");
          spawnScorePopup(endX, endY - 12, `+${item.nilai} Nilai!`, "plus");
        } else if (mode === "reject") {
          spawnScorePopup(endX, endY - 12, `Tidak Muat! (${item.berat}kg)`, "nope");
        }
        if (onArrive) onArrive();
      }
    }

    requestAnimationFrame(step);
  }

  function triggerBasketReaction(wrapId, cls) {
    const el = document.getElementById(wrapId);
    if (!el) return;
    el.classList.remove("catch-bounce", "reject-wobble");
    void el.offsetWidth;
    el.classList.add(cls);
  }

  // ## Langkah JS 5: Fungsi pembaca hasil perhitungan DP & Greedy yang sudah dihitung dari modul Python
  function solveDP(cap) {
    const rec = PYTHON_DATA.byCap[String(cap)].dp;
    return {
      profit: rec.profit,
      weight: rec.weight,
      items: rec.itemIds.map(id => ITEMS[id])
    };
  }

  function simulateGreedy(method, cap) {
    const rec = PYTHON_DATA.byCap[String(cap)].greedy[method.key];
    const steps = rec.steps.map(st => ({
      ...st,
      item: ITEMS[st.itemId]
    }));
    return {
      ordered: steps.map(s => s.item),
      steps,
      finalW: rec.finalW,
      finalP: rec.finalP
    };
  }

  function syncIframeHeight() {
    try {
      if (window.frameElement) {
        const h = document.getElementById("appRoot").offsetHeight + 28;
        window.frameElement.style.height = h + "px";
      }
    } catch (e) {}
  }

  function renderCatalog() {
    document.getElementById("catalogShelf").innerHTML = ITEMS.map(it => `
      <div class="item-chip-card">
        <div class="item-emoji">${it.emoji}</div>
        <div>
          <div class="item-meta-name">${it.nama}</div>
          <div class="item-meta-stats">Berat: <b>${it.berat} kg</b> • Nilai: <b>${it.nilai}</b></div>
          <span class="density-tag">Density: ${it.density.toFixed(2)} /kg</span>
        </div>
      </div>
    `).join("");
  }

  function renderScenarioButtons() {
    const row = document.getElementById("scenarioButtons");
    row.innerHTML = SCENARIOS.map(sc => `
      <button class="preset-btn ${sc.cap === capacity ? "active" : ""}" data-cap="${sc.cap}">
        🌲 ${sc.judul}
        <small>${sc.sub}</small>
      </button>
    `).join("");

    row.querySelectorAll(".preset-btn").forEach(btn => {
      btn.addEventListener("click", () => {
        setCapacity(parseInt(btn.getAttribute("data-cap"), 10));
      });
    });
  }

  // ## Langkah JS 6: Fungsi perender panggung 3 keranjang Greedy beserta status Optimal / Tidak Optimal
  function renderGreedyStage() {
    const opt = solveDP(capacity);
    const stage = document.getElementById("greedyStage");
    const stepText = document.getElementById("stepCounter");

    if (currentStep === 0) {
      stepText.textContent = `Siap Diputar (Langkah 0 / ${ITEMS.length})`;
    } else if (currentStep < ITEMS.length) {
      stepText.textContent = `Berjalan: Langkah ${currentStep} / ${ITEMS.length}`;
    } else {
      stepText.textContent = `Selesai! (${ITEMS.length} / ${ITEMS.length} Barang)`;
    }

    stage.innerHTML = GREEDY_METHODS.map(m => {
      const sim = simulateGreedy(m, capacity);
      const activeSteps = sim.steps.slice(0, currentStep);
      const latest = activeSteps.length > 0 ? activeSteps[activeSteps.length - 1] : null;
      // Sembunyikan item langkah terbaru selama ia masih terbang menuju keranjang
      const visiblePicked = activeSteps
        .filter(s => s.fits && !(s.stepNum === currentStep && inFlightGreedyKeys.has(m.key)))
        .map(s => s.item);

      const curW = latest ? latest.cumW : 0;
      const curP = latest ? latest.cumP : 0;
      const pct = capacity > 0 ? Math.min(100, (curW / capacity) * 100) : 0;
      const finished = currentStep === ITEMS.length && !inFlightGreedyKeys.has(m.key);
      const isOptimal = finished && (sim.finalP === opt.profit);

      const cardClass = finished
        ? (isOptimal ? "greedy-card finished-optimal" : "greedy-card finished-suboptimal")
        : "greedy-card";

      const queueHtml = sim.steps.map((st, idx) => {
        let cls = "q-token";
        if (idx + 1 === currentStep) cls += " inspecting";
        else if (idx + 1 < currentStep) cls += st.fits ? " picked" : " skipped";
        const subMetric = m.key === "density"
          ? `${st.item.density.toFixed(1)}`
          : (m.key === "profit" ? `N:${st.item.nilai}` : `${st.item.berat}kg`);
        return `<span class="${cls}" id="qtok_${m.key}_${idx + 1}">${idx + 1}. ${st.item.emoji} ${st.item.nama} <small>(${subMetric})</small></span>`;
      }).join("");

      let captionHtml = `Klik <b>Putar Animasi</b> untuk menerbangkan barang ke keranjang`;
      if (latest) {
        captionHtml = latest.fits
          ? `<span>${latest.item.emoji} <b>${latest.item.nama}</b> (${latest.item.berat}kg ≤ sisa ${latest.before}kg) → <b style="color:#15803D;">Masuk Keranjang!</b></span>`
          : `<span style="color:#B91C1C;">${latest.item.emoji} <b>${latest.item.nama}</b> (${latest.item.berat}kg &gt; sisa ${latest.before}kg) → <b>Memantul (Tidak Muat)</b></span>`;
      }

      const innerPieces = visiblePicked.length > 0
        ? visiblePicked.map(it => `
            <div class="grocery-piece">
              <span class="g-ico">${it.emoji}</span>
              <span class="g-lbl">${it.nama}</span>
            </div>
          `).join("")
        : `<div class="cavity-empty-text">Keranjang masih kosong...</div>`;

      const basketVisual = buildWovenBasketHTML({
        wrapId: `gbasket_wrap_${m.key}`,
        cavityId: `gbasket_cav_${m.key}`,
        isBig: false,
        badgeText: `${visiblePicked.length} item • Sisa ${capacity - curW} kg`,
        innerHtml: innerPieces
      });

      let verdictHtml = `<div class="verdict-badge verdict-wait">⏳ Menunggu pemeriksaan seluruh barang selesai...</div>`;
      if (finished) {
        if (isOptimal) {
          verdictHtml = `
            <div class="verdict-badge verdict-opt">
              ✅ <b>OPTIMAL!</b> Nilai <b>${sim.finalP}</b> sama dengan nilai maksimum Dynamic Programming (${opt.profit}).
            </div>`;
        } else {
          const diff = opt.profit - sim.finalP;
          verdictHtml = `
            <div class="verdict-badge verdict-sub">
              ⚠️ <b>TIDAK OPTIMAL!</b> Nilai <b>${sim.finalP}</b> (selisih <b>-${diff} poin</b> dari solusi optimal DP = <b>${opt.profit}</b>).
            </div>`;
        }
      }

      return `
        <div class="${cardClass}">
          <div class="greedy-head">
            <div>
              <h4 class="greedy-name">${m.nama}</h4>
              <div class="greedy-rule">${m.aturan}</div>
            </div>
            <span style="font-size:12.5px;font-weight:800;background:#DCFCE7;color:#166534;border:1px solid #86EFAC;padding:4px 10px;border-radius:9px;">
              Nilai: ${curP}
            </span>
          </div>

          <div class="queue-strip">${queueHtml}</div>
          <div class="step-caption-bar">${captionHtml}</div>

          ${basketVisual}

          <div class="progress-wrap">
            <div class="progress-labels">
              <span>Berat Terpakai</span>
              <span>${curW} / ${capacity} kg</span>
            </div>
            <div class="progress-track">
              <div class="progress-fill" style="width:${pct}%;"></div>
            </div>
          </div>

          ${verdictHtml}
        </div>
      `;
    }).join("");

    const optNames = opt.items.map(i => `${i.emoji} <b>${i.nama}</b> (${i.berat}kg, nilai ${i.nilai})`).join(" + ");
    document.getElementById("optimalRefBox").innerHTML = `
      <div class="optimal-ref-title">🏆 Acuan Solusi Optimal (Dynamic Programming) — Kapasitas ${capacity} kg</div>
      <div class="optimal-ref-detail">
        Kombinasi optimal: ${optNames || "Tidak ada"} —
        Total Berat: <b>${opt.weight} / ${capacity} kg</b> • Nilai Maksimum: <b>${opt.profit}</b>
      </div>
    `;

    document.getElementById("btnStep").disabled = currentStep >= ITEMS.length || animTimer !== null;
    document.getElementById("btnFinish").disabled = currentStep >= ITEMS.length;
    syncIframeHeight();
  }

  // ## Langkah JS 7: Majukan 1 langkah pemeriksaan Greedy disertai animasi terbang masuk/memantul di ketiga keranjang
  function advanceGreedyStepWithFlight() {
    if (currentStep >= ITEMS.length) return;
    currentStep += 1;
    const stepNow = currentStep;
    GREEDY_METHODS.forEach(m => inFlightGreedyKeys.add(m.key));
    renderGreedyStage();

    GREEDY_METHODS.forEach(m => {
      const sim = simulateGreedy(m, capacity);
      const st = sim.steps[stepNow - 1];
      const tokEl = document.getElementById(`qtok_${m.key}_${stepNow}`);
      const cavEl = document.getElementById(`gbasket_cav_${m.key}`);

      flyItemArc({
        item: st.item,
        fromEl: tokEl,
        toEl: cavEl,
        mode: st.fits ? "in" : "reject",
        duration: 480,
        onArrive: () => {
          inFlightGreedyKeys.delete(m.key);
          renderGreedyStage();
          triggerBasketReaction(
            `gbasket_wrap_${m.key}`,
            st.fits ? "catch-bounce" : "reject-wobble"
          );
        }
      });
    });
  }

  // ## Langkah JS 8: Pemicu animasi terbang masuk/keluar keranjang saat pengguna memilih sendiri item belanjaan Natal
  function toggleUserItemWithAnimation(itemId) {
    const item = ITEMS.find(x => x.id === itemId);
    if (!item) return;

    const shelfCard = document.getElementById(`pick_card_${itemId}`);
    const basketCav = document.getElementById("user_basket_cavity");

    if (!userSelected.has(itemId)) {
      // Pilih barang -> Terbangkan dari rak masuk ke dalam keranjang anyaman!
      userSelected.add(itemId);
      inFlightUserIds.add(itemId);
      showHint = false;
      renderUserInteractive();

      const fromNow = document.getElementById(`pick_card_${itemId}`) || shelfCard;
      const toNow = document.getElementById("user_basket_cavity") || basketCav;

      flyItemArc({
        item,
        fromEl: fromNow,
        toEl: toNow,
        mode: "in",
        duration: 560,
        onArrive: () => {
          inFlightUserIds.delete(itemId);
          renderUserInteractive();
          const chosenNow = ITEMS.filter(it => userSelected.has(it.id));
          const wNow = chosenNow.reduce((s, x) => s + x.berat, 0);
          triggerBasketReaction(
            "user_basket_wrap",
            wNow > capacity ? "reject-wobble" : "catch-bounce"
          );
        }
      });
    } else {
      // Keluarkan barang -> Terbangkan dari dalam keranjang kembali ke rak!
      const pieceEl = document.getElementById(`in_piece_${itemId}`) || basketCav;
      userSelected.delete(itemId);
      inFlightUserIds.delete(itemId);
      showHint = false;
      renderUserInteractive();

      const targetShelf = document.getElementById(`pick_card_${itemId}`) || shelfCard;
      flyItemArc({
        item,
        fromEl: pieceEl,
        toEl: targetShelf,
        mode: "out",
        duration: 460
      });
    }
  }

  // ## Langkah JS 9: Perender rak belanja interaktif & evaluasi otomatis apakah pilihan pengguna sudah Optimal atau belum
  function renderUserInteractive() {
    const opt = solveDP(capacity);
    const shelf = document.getElementById("interactiveShelf");

    shelf.innerHTML = ITEMS.map(it => {
      const sel = userSelected.has(it.id);
      return `
        <div class="pick-card ${sel ? "selected" : ""}" id="pick_card_${it.id}" data-id="${it.id}">
          <div class="item-emoji">${it.emoji}</div>
          <div>
            <div class="item-meta-name">${it.nama}</div>
            <div class="item-meta-stats">Berat: <b>${it.berat} kg</b> • Nilai: <b>${it.nilai}</b></div>
            <span class="density-tag">Rasio: ${it.density.toFixed(2)}</span>
          </div>
          <span class="pick-action-pill">${sel ? "Di Keranjang ✓" : "+ Masukkan"}</span>
        </div>
      `;
    }).join("");

    shelf.querySelectorAll(".pick-card").forEach(card => {
      card.addEventListener("click", () => {
        const id = parseInt(card.getAttribute("data-id"), 10);
        toggleUserItemWithAnimation(id);
      });
    });

    const chosenAll = ITEMS.filter(it => userSelected.has(it.id));
    const visibleInBasket = chosenAll.filter(it => !inFlightUserIds.has(it.id));
    const totalW = chosenAll.reduce((s, x) => s + x.berat, 0);
    const totalP = chosenAll.reduce((s, x) => s + x.nilai, 0);

    document.getElementById("userCapBadge").textContent = `Kapasitas Maks: ${capacity} kg`;
    document.getElementById("userWeightText").textContent = `${totalW} / ${capacity} kg`;
    document.getElementById("uStatWeight").textContent = `${totalW} kg`;
    document.getElementById("uStatProfit").textContent = `${totalP}`;
    document.getElementById("uStatOptimal").textContent = `${opt.profit}`;

    const innerUserHtml = visibleInBasket.length > 0
      ? visibleInBasket.map(it => `
          <div class="grocery-piece removable" id="in_piece_${it.id}" data-rm="${it.id}" title="Klik untuk keluarkan dari keranjang">
            <span class="g-rm">✕</span>
            <span class="g-ico">${it.emoji}</span>
            <span class="g-lbl">${it.nama} (${it.berat}kg)</span>
          </div>
        `).join("")
      : `<div class="cavity-empty-text">Keranjang anyaman masih kosong.<br>Klik belanjaan Natal di rak sebelah kiri untuk memasukkannya!</div>`;

    document.getElementById("userRealBasketMount").innerHTML = buildWovenBasketHTML({
      wrapId: "user_basket_wrap",
      cavityId: "user_basket_cavity",
      isBig: true,
      badgeText: `${chosenAll.length} Barang • ${totalW}/${capacity} kg • Nilai ${totalP}`,
      innerHtml: innerUserHtml
    });

    document.querySelectorAll("#user_basket_cavity [data-rm]").forEach(piece => {
      piece.addEventListener("click", (ev) => {
        ev.stopPropagation();
        const id = parseInt(piece.getAttribute("data-rm"), 10);
        toggleUserItemWithAnimation(id);
      });
    });

    const bar = document.getElementById("userWeightBar");
    const pct = capacity > 0 ? Math.min(100, (totalW / capacity) * 100) : 100;
    bar.style.width = pct + "%";

    const panel = document.getElementById("userBasketPanel");
    const banner = document.getElementById("userStatusBanner");
    panel.classList.remove("overweight", "is-optimal");

    if (chosenAll.length === 0) {
      bar.style.background = "linear-gradient(90deg, #22C55E, #15803D)";
      banner.className = "user-status-banner status-empty";
      banner.innerHTML = `🧺 <b>Keranjang Masih Kosong.</b> Klik item belanjaan Natal di rak kiri agar terbang masuk ke keranjang hingga mencapai nilai optimal <b>${opt.profit}</b> (maks <b>${capacity} kg</b>)!`;
    } else if (totalW > capacity) {
      bar.style.background = "#DC2626";
      panel.classList.add("overweight");
      banner.className = "user-status-banner status-over";
      banner.innerHTML = `🚨 <b>MELEBIHI KAPASITAS KERANJANG!</b><br>Total berat <b>${totalW} kg</b> melampaui batas keranjang <b>${capacity} kg</b> (+${totalW - capacity} kg berlebih). Klik barang di dalam keranjang untuk mengeluarkannya!`;
    } else if (totalP === opt.profit) {
      bar.style.background = "linear-gradient(90deg, #22C55E, #15803D)";
      panel.classList.add("is-optimal");
      banner.className = "user-status-banner status-opt";
      banner.innerHTML = `🎉🎄 <b>SUDAH OPTIMAL!</b><br>Isi keranjangmu muat sempurna (<b>${totalW} / ${capacity} kg</b>) dan mencapai nilai maksimum tertinggi yaitu <b>${totalP}</b>!`;
    } else {
      bar.style.background = "#F59E0B";
      const matchedGreedy = GREEDY_METHODS.filter(m => {
        const sim = simulateGreedy(m, capacity);
        const gIds = sim.steps.filter(s => s.fits).map(s => s.item.id).sort().join(",");
        const uIds = chosenAll.map(c => c.id).sort().join(",");
        return gIds === uIds;
      }).map(m => m.nama);

      const greedyNote = matchedGreedy.length > 0
        ? `<br>💡 <i>Pilihanmu saat ini sama dengan hasil heuristik <b>${matchedGreedy.join(" & ")}</b> yang belum optimal pada kapasitas ${capacity} kg.</i>`
        : "";

      const hintNote = showHint
        ? `<br>🎁 <b>Petunjuk:</b> Coba masukkan <b>${opt.items[0].emoji} ${opt.items[0].nama}</b> dalam kombinasi ${opt.items.length} barang optimal.`
        : "";

      banner.className = "user-status-banner status-sub";
      banner.innerHTML = `⚠️ <b>BELUM OPTIMAL!</b><br>Belanjaanmu muat (<b>${totalW} / ${capacity} kg</b>) dengan nilai <b>${totalP}</b>, tetapi masih kurang <b>${opt.profit - totalP} poin</b> dari solusi optimal (<b>${opt.profit}</b>).${greedyNote}${hintNote}`;
    }

    syncIframeHeight();
  }

  function stopAnim() {
    if (animTimer !== null) {
      clearInterval(animTimer);
      animTimer = null;
    }
    const playBtn = document.getElementById("btnPlay");
    playBtn.textContent = currentStep >= ITEMS.length ? "▶ Putar Ulang Animasi" : "▶ Putar Animasi Semua Greedy";
    document.getElementById("btnStep").disabled = currentStep >= ITEMS.length;
  }

  function togglePlay() {
    if (animTimer !== null) {
      stopAnim();
      return;
    }
    if (currentStep >= ITEMS.length) {
      currentStep = 0;
      inFlightGreedyKeys.clear();
      renderGreedyStage();
    }
    const delay = parseInt(document.getElementById("speedSelect").value, 10);
    document.getElementById("btnPlay").textContent = "⏸ Jeda Animasi";
    document.getElementById("btnStep").disabled = true;

    advanceGreedyStepWithFlight();
    if (currentStep >= ITEMS.length) {
      stopAnim();
      return;
    }

    animTimer = setInterval(() => {
      advanceGreedyStepWithFlight();
      if (currentStep >= ITEMS.length) {
        stopAnim();
      }
    }, delay);
  }

  function setCapacity(newCap) {
    stopAnim();
    clearAutoOptimalTimers();
    capacity = newCap;
    currentStep = 0;
    inFlightGreedyKeys.clear();
    showHint = false;
    document.getElementById("capRange").value = String(capacity);
    document.getElementById("capDisplay").textContent = capacity + " kg";
    renderScenarioButtons();
    renderGreedyStage();
    renderUserInteractive();
  }

  document.getElementById("capRange").addEventListener("input", (e) => {
    setCapacity(parseInt(e.target.value, 10));
  });
  document.getElementById("btnPlay").addEventListener("click", togglePlay);
  document.getElementById("btnStep").addEventListener("click", () => {
    if (currentStep < ITEMS.length) {
      advanceGreedyStepWithFlight();
    }
  });
  document.getElementById("btnFinish").addEventListener("click", () => {
    stopAnim();
    inFlightGreedyKeys.clear();
    currentStep = ITEMS.length;
    renderGreedyStage();
  });
  document.getElementById("btnResetAnim").addEventListener("click", () => {
    stopAnim();
    inFlightGreedyKeys.clear();
    currentStep = 0;
    renderGreedyStage();
  });

  document.getElementById("btnClearUser").addEventListener("click", () => {
    clearAutoOptimalTimers();
    userSelected.clear();
    inFlightUserIds.clear();
    showHint = false;
    renderUserInteractive();
  });
  document.getElementById("btnHintUser").addEventListener("click", () => {
    showHint = true;
    renderUserInteractive();
  });
  document.getElementById("btnAutoOptimal").addEventListener("click", () => {
    clearAutoOptimalTimers();
    const opt = solveDP(capacity);
    userSelected.clear();
    inFlightUserIds.clear();
    showHint = false;
    renderUserInteractive();
    // Terbangkan barang-barang optimal satu per satu secara beruntun ke dalam keranjang!
    opt.items.forEach((it, idx) => {
      const tid = setTimeout(() => {
        if (!userSelected.has(it.id)) {
          toggleUserItemWithAnimation(it.id);
        }
      }, idx * 190);
      autoOptimalTimers.push(tid);
    });
  });

  renderCatalog();
  renderScenarioButtons();
  renderGreedyStage();
  renderUserInteractive();

  if (typeof ResizeObserver !== "undefined") {
    new ResizeObserver(() => syncIframeHeight()).observe(document.getElementById("appRoot"));
  }
  window.addEventListener("load", syncIframeHeight);
</script>
</body>
</html>
"""
    ## Sisipkan JSON hasil perhitungan Python ke placeholder di dalam template script animasi
    return html_template.replace("__DATA_PERHITUNGAN_PYTHON__", json_perhitungan)


## Langkah 3: Fungsi utama Streamlit untuk menampilkan halaman Menu 2 (UI Animasi Pembelajaran)
def tampilkan_ui_animasi(on_buka_di_tabel: Callable[[], None] | None = None):
    """Merender seluruh halaman Menu UI Animasi Pembelajaran (Belanja Natal)."""
    ## Tahap 3a: Siapkan data perhitungan Greedy & DP dari Python lalu bangun HTML animasinya
    data_perhitungan = siapkan_data_perhitungan_animasi()
    html_animasi = bangun_html_animasi_natal(data_perhitungan)
    ## Tahap 3b: Tampilkan komponen animasi interaktif pada halaman Streamlit
    if hasattr(st, "iframe"):
        st.iframe(html_animasi, width="stretch", height="content")
    else:
        components.html(html_animasi, height=1520, scrolling=True)

    ## Tahap 3c: Tampilkan tabel ringkasan perbandingan kelima skenario kapasitas Belanja Natal
    with st.expander("📋 Ringkasan Perbandingan Skenario Optimal vs Tidak Optimal (5 Belanjaan Natal)"):
        barang_natal_tuple = [(b["Nama barang"], b["Berat"], b["Nilai"]) for b in DATA_NATAL]
        baris_skenario = []
        for kap_uji, keterangan in [
            (10, "Semua Greedy Tidak Optimal"),
            (11, "Hanya Greedy by Density yang Optimal"),
            (9, "Greedy by Weight & Density Optimal"),
            (18, "Hanya Greedy by Profit yang Optimal"),
            (20, "Semua Metode Greedy Optimal"),
        ]:
            _, dp_u = hitung_knapsack(barang_natal_tuple, kap_uji)
            opt_val = dp_u[len(barang_natal_tuple)][kap_uji]
            p_prof = sum(
                barang_natal_tuple[i][2]
                for i in langkah_greedy(barang_natal_tuple, kap_uji, "Greedy by Profit")[0]
            )
            p_weig = sum(
                barang_natal_tuple[i][2]
                for i in langkah_greedy(barang_natal_tuple, kap_uji, "Greedy by Weight")[0]
            )
            p_dens = sum(
                barang_natal_tuple[i][2]
                for i in langkah_greedy(barang_natal_tuple, kap_uji, "Greedy by Density")[0]
            )
            baris_skenario.append(
                {
                    "Kapasitas Keranjang": f"{kap_uji} kg",
                    "Karakteristik Skenario": keterangan,
                    "Greedy by Profit": f"{p_prof} ({'Optimal ✅' if p_prof == opt_val else 'Tidak Optimal ⚠️'})",
                    "Greedy by Weight": f"{p_weig} ({'Optimal ✅' if p_weig == opt_val else 'Tidak Optimal ⚠️'})",
                    "Greedy by Density": f"{p_dens} ({'Optimal ✅' if p_dens == opt_val else 'Tidak Optimal ⚠️'})",
                    "Solusi Optimal (DP)": f"{opt_val} 🏆",
                }
            )
        st.dataframe(pd.DataFrame(baris_skenario), hide_index=True, width="stretch")

    ## Tahap 3d: Tombol pintas untuk memuat kelima barang Natal langsung ke Menu 3 (Tabel & Langkah Greedy)
    if on_buka_di_tabel is not None:
        kol_aksi = st.columns([2.2, 2.8])
        with kol_aksi[0]:
            if st.button(
                "📥 Muat Data Belanja Natal ke Tabel & Langkah Greedy →",
                type="primary",
                width="stretch",
            ):
                on_buka_di_tabel()
