import json

import streamlit as st
from common import load, num

# ============ EDIT DI SINI ============
SUBJUDUL = "Latar belakang, tujuan, dan data di balik dashboard Bali Christmas Stay."

LATAR = (
    "Bali selalu menjadi salah satu tujuan favorit untuk liburan Natal dan akhir tahun banyak orang. Pada periode ini tarif hotel cenderung naik "
    "dan sangat beragam antarwilayah, dari penginapan sederhana hingga vila mewah. Calon tamu biasanya membandingkan pilihan di "
    "platform seperti Booking.com, tetapi dengan lebih dari seribu hotel, sulit menilai apakah harga sebuah hotel sebanding dengan "
    "kualitasnya. Rating dan ulasan tamu memang membantu, namun hotel berating tinggi belum tentu terjangkau, dan hotel murah belum "
    "tentu memuaskan."
)

TUJUAN = [
    "Memetakan sebaran harga, rating, dan fasilitas hotel di 25 wilayah Bali untuk menginap 24–25 Desember 2026.",
    "Mengidentifikasi faktor yang berkaitan dengan harga dan rating hotel menggunakan model supervised learning (regresi dan klasifikasi).",
    "Menyusun Value Score untuk membantu wisatawan menemukan hotel yang paling sepadan dengan harganya.",
    "Memberikan rekomendasi aksi bagi wisatawan dan pemilik hotel berdasarkan hasil analisis.",
]

INFO_DATA = [  # (label, isi)
    ("Sumber", "Booking.com"),
    ("Metode", "Web scraping halaman hasil pencarian per wilayah dan halaman detail hotel"),
    ("Tanggal pengambilan", "9 September 2026"),
    ("Skenario pencarian", "Menginap 24–25 Des 2026, 1 kamar, 2 orang dewasa"),
    ("Unit data", "Satu baris = satu hotel, dengan harga kamar termurah yang tersedia"),
]

KOLOM = [  # (kelompok, kolom, keterangan)
    ("Identitas", "id_hotel, nama, link_detail", "Kode unik, nama, dan tautan halaman hotel di Booking.com"),
    ("Lokasi", "wilayah, sub_area, latitude, longitude, alamat_lengkap", "Wilayah (25 kota), area yang lebih kecil, dan titik koordinat"),
    ("Harga", "harga_rp, harga_asli_rp, diskon", "Harga per malam, harga sebelum diskon, dan status diskon"),
    ("Ulasan", "rating_skor, rating_kategori, jumlah_ulasan", "Rating 1–10, kategorinya (mis. Luar biasa), dan banyaknya ulasan"),
    ("Kebijakan", "termasuk_sarapan, pembatalan_gratis, tanpa_prabayar, info_menginap", "Sarapan, pembatalan, pembayaran, dan info kamar"),
    ("Fasilitas", "fasilitas_populer, semua_fasilitas, jumlah_fasilitas, beachfront, dekat_pantai, …",
     "Daftar dan jumlah fasilitas, serta posisi terhadap pantai"),
    ("Asal data", "sumber_data, sumber_pencarian", "Dari halaman mana data hotel diambil"),
]
# ======================================

h, _ = load()
M = json.load(open("data/model.json", encoding="utf-8"))

st.html("""<style>
@import url("https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL@24,500,1");
.stApp {background: #FFEFE3 url("app/static/pasar.jpg") center / cover fixed no-repeat !important;}
[data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"] {background: transparent !important;}
.block-container, [data-testid="stMainBlockContainer"] {max-width: 100% !important; padding: 1.6vw 2.2vw 3vw 2.2vw !important;}

.judul {font-size: 2.44vw; font-weight: 700; color: #1b1b1b; line-height: 1.15;}
.sub {font-size: clamp(12px, .94vw, 16px); color: #55666e; margin-top: .2vw;}
.st-key-ke_dash a {background: #0095AE; border-radius: 999px; justify-content: center; padding: .55vw 1.6vw !important;}
.st-key-ke_dash a:hover {background: #0A6E80;}
.st-key-ke_dash a p, .st-key-ke_dash a span {color: #fff !important; font-size: clamp(13px, 1.04vw, 18px) !important; font-weight: 700;}

.kpis {display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: .8rem;}
.kpi {position: relative; background: rgba(255,255,255,.7); border: .12vw solid rgba(255,255,255,.9); border-radius: 1vw; padding: .7rem 3.6rem .7rem 1rem;}
.kl {font-size: clamp(11px, .9vw, 15px); font-weight: 600; color: #0A6E80; line-height: 1.2;}
.kv {font-size: clamp(18px, 1.75vw, 29px); font-weight: 800; color: #1b1b1b; line-height: 1.1; white-space: nowrap; margin: .3rem 0;}
.ks {font-size: clamp(10px, .83vw, 14px); color: #555; line-height: 1.2;}
.ik {position: absolute; top: .7rem; right: .7rem; font-family: "Material Symbols Rounded"; font-size: 22px; color: #0095AE;
     background: #DDF4F8; width: 2.4rem; height: 2.4rem; border-radius: 50%; display: flex; align-items: center; justify-content: center;}

[class*="st-key-card"] {background: rgba(255,255,255,.55); border: .12vw solid rgba(255,255,255,.9); border-radius: 1.2vw; padding: 1.2vw 1.4vw;}
.bk {display: grid; grid-template-columns: auto 1fr; column-gap: 1vw;}
.bk .ic {width: clamp(34px, 2.6vw, 46px); height: clamp(34px, 2.6vw, 46px); border-radius: 50%; background: #0095AE; color: #fff;
         display: flex; align-items: center; justify-content: center; font-family: "Material Symbols Rounded"; font-size: clamp(18px, 1.4vw, 24px);}
.ct {font-size: clamp(14px, 1.2vw, 21px); font-weight: 700; color: #111; margin-bottom: .4vw;}
.tx {font-size: clamp(12px, .94vw, 16px); color: #1b1b1b; line-height: 1.6;}
ol.tj {margin: 0; padding-left: 1.2em;} ol.tj li {font-size: clamp(12px, .94vw, 16px); color: #1b1b1b; line-height: 1.55; margin-bottom: .35vw;}

.info {display: grid; grid-template-columns: max-content 1fr; gap: .45vw 1.2vw; font-size: clamp(12px, .94vw, 16px); line-height: 1.4;}
.info .k {font-weight: 700; color: #0A6E80;} .info .v {color: #1b1b1b;}
table.kol {width: 100%; border-collapse: collapse; font-size: clamp(11px, .85vw, 14px);}
table.kol th {text-align: left; color: #0A6E80; font-weight: 700; padding: .4vw .6vw; border-bottom: .12vw solid #0095AE;}
table.kol td {padding: .45vw .6vw; border-bottom: 1px solid rgba(0,0,0,.07); color: #1b1b1b; vertical-align: top; line-height: 1.4;}
table.kol td:first-child {font-weight: 700; white-space: nowrap;}
table.kol code {font-family: inherit; font-size: .95em; background: #DDF4F8; color: #0A6E80; border-radius: .3vw; padding: 0 .3vw;}
.kc {font-size: clamp(11px, .85vw, 14px); color: #55666e; line-height: 1.45; margin-top: .6vw;}
</style>""")

# --- judul + tombol masuk dashboard
kt, kn = st.columns([70, 30], vertical_alignment="center")
kt.html(f'<div class="judul">About the Project</div><div class="sub">{SUBJUDUL}</div>')
with kn.container(horizontal=True, horizontal_alignment="right"):
    with st.container(key="ke_dash", width="content"):
        st.page_link("app_pages/eksplorasi.py", label="Masuk ke Dashboard", icon=":material/arrow_forward:")

# --- ringkasan data
KARTU_KPI = [
    ("hotel", "Jumlah Hotel", num(len(h)), f"{num(M['n_model'])} di antaranya punya rating"),
    ("location_on", "Wilayah", str(h.lokasi.nunique()), "sesuai filter kota Booking.com"),
    ("view_column", "Kolom Data", str(M["n_kolom"]), "setelah dibersihkan"),
    ("calendar_month", "Tanggal Menginap", "24–25 Des", "2026 · 1 malam, 2 dewasa"),
]
st.html('<div class="kpis">' + "".join(
    f'<div class="kpi"><div class="kl">{lb}</div><div class="kv">{val}</div><div class="ks">{sub}</div><div class="ik">{ik}</div></div>'
    for ik, lb, val, sub in KARTU_KPI) + "</div>")

# --- latar belakang + tujuan
a, b = st.columns(2, gap="small")
with a.container(key="card_latar", height="stretch"):
    st.html(f'<div class="bk"><div class="ic">flag</div><div><div class="ct">Latar Belakang</div><div class="tx">{LATAR}</div></div></div>')
with b.container(key="card_tujuan", height="stretch"):
    st.html('<div class="bk"><div class="ic">target</div><div><div class="ct">Tujuan</div><ol class="tj">'
            + "".join(f"<li>{t}</li>" for t in TUJUAN) + "</ol></div></div>")

# --- data overview
with st.container(key="card_data"):
    st.html('<div class="ct">Data Overview</div>')
    c, d = st.columns([1, 1.9], gap="large")
    c.html('<div class="info">' + "".join(f'<div class="k">{k}</div><div class="v">{v}</div>' for k, v in INFO_DATA) + "</div>"
           '<div class="kc">Rincian pembersihan data dan kondisi data '
           'ada di halaman Insights.</div>')
    d.html('<table class="kol"><tr><th>Kelompok</th><th>Kolom</th><th>Isi</th></tr>' + "".join(
        f'<tr><td>{g}</td><td>{"".join(f"<code>{x.strip()}</code> " for x in k.split(","))}</td><td>{ket}</td></tr>' for g, k, ket in KOLOM)
        + "</table>")