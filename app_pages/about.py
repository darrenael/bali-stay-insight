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
.sub {font-size: clamp(12px, .94vw, 16px); color: #55666e; margin-top: .2vw;}
.st-key-ke_dash a {background: #0095AE; border-radius: 999px; justify-content: center; padding: .55vw 1.6vw !important;
                   box-shadow: 0 6px 16px rgba(0,149,174,.20); transition: background-color .35s ease, transform .65s cubic-bezier(0.16, 1, 0.3, 1), box-shadow .65s cubic-bezier(0.16, 1, 0.3, 1);}
.st-key-ke_dash a:hover {background: #0A6E80; transform: translateY(-2px); box-shadow: 0 8px 20px rgba(10,110,128,.25);}
.st-key-ke_dash a:active {transform: scale(0.98) !important;}
.st-key-ke_dash a p, .st-key-ke_dash a span {color: #fff !important; font-size: clamp(13px, 1.04vw, 18px) !important; font-weight: 700;}

.bk {display: grid; grid-template-columns: auto 1fr; column-gap: 1vw;}
.bk .ic {width: clamp(34px, 2.6vw, 46px); height: clamp(34px, 2.6vw, 46px); border-radius: 50%; background: #0095AE; color: #fff;
         display: flex; align-items: center; justify-content: center; font-family: "Material Symbols Rounded"; font-size: clamp(18px, 1.4vw, 24px);
         box-shadow: 0 4px 12px rgba(0,149,174,.20);}
.ct-row {justify-content: flex-start; margin-bottom: .6rem;}
.tx {font-size: clamp(12px, .94vw, 16px); color: #1b1b1b; line-height: 1.6;}
ol.tj {margin: 0; padding-left: 1.2em;} ol.tj li {font-size: clamp(12px, .94vw, 16px); color: #1b1b1b; line-height: 1.55; margin-bottom: .35vw;}

.info {display: grid; grid-template-columns: max-content 1fr; gap: .45vw 1.2vw; font-size: clamp(12px, .94vw, 16px); line-height: 1.45;}
.info .k {font-weight: 700; color: #0A6E80; padding-bottom: 4px; border-bottom: 1px solid rgba(10,61,77,.07);}
.info .v {color: #1b1b1b; padding-bottom: 4px; border-bottom: 1px solid rgba(10,61,77,.07);}
table.kol {width: 100%; border-collapse: collapse; font-size: clamp(11px, .85vw, 14px);}
table.kol th {text-align: left; color: #0A6E80; font-weight: 700; padding: .4vw .6vw; border-bottom: .12vw solid #0095AE;}
table.kol td {padding: .48vw .6vw; border-bottom: 1px solid rgba(0,0,0,.07); color: #1b1b1b; vertical-align: top; line-height: 1.4;}
table.kol td:first-child {font-weight: 700; white-space: nowrap;}
table.kol code {font-family: inherit; font-size: .92em; font-weight: 600; background: #E4F6FA; color: #0A6E80;
                border: 1px solid rgba(0,149,174,.22); border-radius: 6px; padding: 1px 6px; display: inline-block; margin: 1px 2px 1px 0;}
.kc {font-size: clamp(11px, .85vw, 14px); color: #55666e; line-height: 1.45; margin-top: .7vw;}

@media (max-width: 640px) {
    .st-key-ke_dash, .st-key-ke_dash a {width: 100% !important; padding: 10px 16px !important;}
    .info {grid-template-columns: 1fr !important; gap: 2px !important;}
    .info .k {border-bottom: none; padding-bottom: 0; margin-top: 6px;}
    .info .v {padding-bottom: 6px;}
    table.kol {display: block; overflow-x: auto; -webkit-overflow-scrolling: touch;}
    table.kol td:first-child {white-space: normal;}
}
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
    st.html('<div class="ct-row"><span class="ct-ico">table_chart</span><span class="ct">Data Overview</span></div>')
    c, d = st.columns([1, 1.9], gap="large")
    c.html('<div class="info">' + "".join(f'<div class="k">{k}</div><div class="v">{v}</div>' for k, v in INFO_DATA) + "</div>"
           '<div class="kc">Rincian pembersihan data dan kondisi data '
           'ada di halaman Insights.</div>')
    d.html('<table class="kol"><tr><th>Kelompok</th><th>Kolom</th><th>Isi</th></tr>' + "".join(
        f'<tr><td>{g}</td><td>{"".join(f"<code>{x.strip()}</code> " for x in k.split(","))}</td><td>{ket}</td></tr>' for g, k, ket in KOLOM)
        + "</table>")