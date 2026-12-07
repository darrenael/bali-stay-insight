import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from common import load, num

dec = lambda x, d=2: f"{x:.{d}f}".replace(".", ",")
pct = lambda x, d=0: f"{x * 100:.{d}f}%".replace(".", ",")
NAV = [("home", "app_pages/home.py", "Home"), ("eks", "app_pages/eksplorasi.py", "Market Overview"),
       ("det", "app_pages/detail.py", "Hotel Finder"), ("beh", "app_pages/behind.py", "Insights")]
NAMA_SKOR = "Value Score"
S = st.session_state
S.setdefault("beh_tab", "A")
TEAL, MERAH, GELAP = "#0095AE", "#CD0B0B", "#1b1b1b"
# toolbar grafik: hanya tombol "reset zoom" (muncul saat kursor di atas grafik); klik dua kali di grafik juga mengembalikan tampilan
CFG = {"displayModeBar": "hover", "modeBarButtons": [["resetScale2d"]], "displaylogo": False}

# semua angka di halaman ini dibaca dari data/model.json (dibuat oleh prep_data.py dari dataset final)
M = json.load(open("data/model.json", encoding="utf-8"))
REG, KLS, ALUR = M["regresi"], M["klasifikasi"], M["alur"]


@st.cache_data
def load_pred():
    return pd.read_csv("data/prediksi.csv")


def set_tab(t): S.beh_tab = t


def grafik(fig, tinggi):
    fig.update_layout(height=tinggi, margin=dict(l=0, r=10, t=8, b=0), paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(size=12, color=GELAP), showlegend=False)
    return fig


def bar_efek(nilai, fmt, tinggi=360, warna_tunggal=None):  # nilai: {label: angka}; positif teal, negatif merah
    d = sorted(nilai.items(), key=lambda kv: kv[1])
    warna = [warna_tunggal or (TEAL if v >= 0 else MERAH) for _, v in d]
    fig = go.Figure(go.Bar(x=[v for _, v in d], y=[k for k, _ in d], orientation="h", marker_color=warna,
                           text=[fmt(v) for _, v in d], textposition="outside", cliponaxis=False, hovertemplate="%{y}: %{text}<extra></extra>"))
    fig.update_xaxes(zeroline=True, zerolinecolor="#55666e", gridcolor="rgba(0,0,0,.08)", showticklabels=False)
    return grafik(fig, tinggi)


# warna & gaya sama dengan halaman Eksplorasi Pasar dan Detail Hotel
st.html("""<style>
@import url("https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL@24,500,1");
.stApp {background: #FFEFE3 url("app/static/pasar.jpg") center / cover fixed no-repeat !important;}
[data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"] {background: transparent !important;}
.block-container, [data-testid="stMainBlockContainer"] {max-width: 100% !important; padding: 1.6vw 2.2vw 3vw 2.2vw !important;}

.judul {font-size: 2.44vw; font-weight: 700; color: #1b1b1b; white-space: nowrap;}
[class*="st-key-nav_"] [data-testid="stElementContainer"], [class*="st-key-nav_"] [data-testid="stPageLink"], [class*="st-key-nav_"] a {width: 100% !important;}
[class*="st-key-nav_"] a {background: #fff; border-radius: .8vw; justify-content: center; padding: .9vw 0 !important;}
[class*="st-key-nav_"] a p {font-size: 1.04vw !important; font-weight: 500; color: #111;}
.st-key-nav_beh a {background: #0095AE;}
.st-key-nav_beh a p {color: #fff !important; font-weight: 700;}

[class*="st-key-card"] {background: rgba(255,255,255,.55); border: .12vw solid rgba(255,255,255,.9); border-radius: 1.2vw; padding: 1vw 1.2vw;}
.ct {font-size: clamp(14px, 1.2vw, 21px); font-weight: 700; color: #111; margin-bottom: .3vw;}
.sb {font-size: clamp(12px, .94vw, 16px); font-weight: 600; color: #55666e; margin: .2vw 0 0;}
.tx {font-size: clamp(12px, .94vw, 16px); color: #1b1b1b; line-height: 1.5;}
.kc {font-size: clamp(11px, .85vw, 14px); color: #55666e; line-height: 1.45;}
.mini {background: rgba(255,255,255,.7); border: .12vw solid rgba(255,255,255,.9); border-radius: 1vw; padding: .6rem .9rem; margin-bottom: .5vw;}
.mini .kl {font-size: clamp(11px, .9vw, 15px); font-weight: 600; color: #0A6E80;}
.mini .kv {font-size: clamp(18px, 1.6vw, 27px); font-weight: 800; color: #1b1b1b; line-height: 1.2;}
.mini .ks {font-size: clamp(10px, .83vw, 14px); color: #555;}

/* metodologi: 5 langkah berjajar ke samping */
.alur {display: grid; grid-template-columns: repeat(5, 1fr); gap: 1.6vw; margin-top: .3vw;}
.lk {position: relative; display: flex; flex-direction: column; gap: .35vw;
     background: rgba(255,255,255,.75); border: .12vw solid rgba(255,255,255,.95); border-radius: 1vw; padding: .9vw 1vw;}
.lk:not(:last-child)::after {content: "→"; position: absolute; right: -1.25vw; top: 50%; transform: translateY(-50%);
     font-size: clamp(13px, 1.1vw, 20px); font-weight: 800; color: #0095AE; line-height: 1;}
.lk .no {width: clamp(24px, 1.9vw, 34px); height: clamp(24px, 1.9vw, 34px); border-radius: 50%; background: #0095AE; color: #fff;
     font-weight: 800; font-size: clamp(12px, .95vw, 17px); display: flex; align-items: center; justify-content: center;}
.lk .jd {font-size: clamp(13px, 1.04vw, 18px); font-weight: 800; color: #111; line-height: 1.25;}
.lk .ds {font-size: clamp(11px, .85vw, 14px); color: #333; line-height: 1.45; flex: 1;}
.lk .out {align-self: flex-start; background: #DDF4F8; color: #0A6E80; font-weight: 700; font-size: clamp(10px, .8vw, 13px); border-radius: .5vw; padding: .25vw .6vw;}
.lk.aktif {background: #0095AE; border-color: #0095AE;} .lk.aktif .jd, .lk.aktif .ds {color: #fff;}
.lk.aktif .no {background: #fff; color: #0095AE;} .lk.aktif .out {background: rgba(255,255,255,.2); color: #fff;}
.mr, .pnl {display: none;}
.lk {cursor: pointer; user-select: none;}
.hint {font-size: clamp(11px, .85vw, 14px); font-weight: 500; color: #55666e;}
.pnl {animation: muncul .35s ease-out;}
#met1:checked ~ .p1 {display: block;}
#met1:checked ~ .alur label[for="met1"] {background: #0095AE; border-color: #0095AE;}
#met2:checked ~ .p2 {display: block;}
#met2:checked ~ .alur label[for="met2"] {background: #0095AE; border-color: #0095AE;}
#met3:checked ~ .p3 {display: block;}
#met3:checked ~ .alur label[for="met3"] {background: #0095AE; border-color: #0095AE;}
#met4:checked ~ .p4 {display: block;}
#met4:checked ~ .alur label[for="met4"] {background: #0095AE; border-color: #0095AE;}
#met5:checked ~ .p5 {display: block;}
#met5:checked ~ .alur label[for="met5"] {background: #0095AE; border-color: #0095AE;}
#met1:checked ~ .alur label[for="met1"] .jd, #met1:checked ~ .alur label[for="met1"] .ds {color: #fff;}
#met1:checked ~ .alur label[for="met1"] .no {background: #fff; color: #0095AE;}
#met1:checked ~ .alur label[for="met1"] .out {background: rgba(255,255,255,.2); color: #fff;}
#met2:checked ~ .alur label[for="met2"] .jd, #met2:checked ~ .alur label[for="met2"] .ds {color: #fff;}
#met2:checked ~ .alur label[for="met2"] .no {background: #fff; color: #0095AE;}
#met2:checked ~ .alur label[for="met2"] .out {background: rgba(255,255,255,.2); color: #fff;}
#met3:checked ~ .alur label[for="met3"] .jd, #met3:checked ~ .alur label[for="met3"] .ds {color: #fff;}
#met3:checked ~ .alur label[for="met3"] .no {background: #fff; color: #0095AE;}
#met3:checked ~ .alur label[for="met3"] .out {background: rgba(255,255,255,.2); color: #fff;}
#met4:checked ~ .alur label[for="met4"] .jd, #met4:checked ~ .alur label[for="met4"] .ds {color: #fff;}
#met4:checked ~ .alur label[for="met4"] .no {background: #fff; color: #0095AE;}
#met4:checked ~ .alur label[for="met4"] .out {background: rgba(255,255,255,.2); color: #fff;}
#met5:checked ~ .alur label[for="met5"] .jd, #met5:checked ~ .alur label[for="met5"] .ds {color: #fff;}
#met5:checked ~ .alur label[for="met5"] .no {background: #fff; color: #0095AE;}
#met5:checked ~ .alur label[for="met5"] .out {background: rgba(255,255,255,.2); color: #fff;}
.pp a {color: #0A6E80; font-weight: 600; text-decoration: none; border-bottom: 1px dotted #0A6E80;}
.subj {display: flex; align-items: center; gap: .6vw; margin: 1.4vw 0 .2vw; font-size: clamp(13px, 1.04vw, 18px); font-weight: 800; color: #111;}
.subj span {background: #0095AE; color: #fff; border-radius: 999px; padding: .15vw .7vw; font-size: clamp(10px, .8vw, 13px);}
.minis {display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: .6vw;}
.minis .mini {margin-bottom: 0; display: flex; flex-direction: column; justify-content: center;}   /* isi kotak KPI di tengah (atas-bawah) */
.st-key-card_data > [data-testid="stElementContainer"]:has(.sb) {margin-top: auto;}                  /* judul + grafik di tengah ruang kosong */
.st-key-card_data > [data-testid="stElementContainer"]:has([data-testid="stPlotlyChart"]) {margin-bottom: auto;}
.cat {border: .12vw dashed #0095AE; border-radius: .8vw; padding: .5vw .9vw; margin-top: .9vw; font-size: clamp(11px, .85vw, 14px); color: #333;}

[class*="st-key-tab_"] button {background: rgba(255,255,255,.7); border: .12vw solid #fff; border-radius: .8vw; padding: .65vw 0; min-height: 0;}
[class*="st-key-tab_"] button p {font-size: clamp(13px, 1.04vw, 18px); font-weight: 600; color: #111;}
.pil {display: inline-block; float: right; background: #0095AE; color: #fff; font-weight: 700; font-size: clamp(13px, 1.04vw, 18px); border-radius: .8vw; padding: .6vw 1.4vw;}
.lgd {font-size: clamp(11px, .85vw, 14px); color: #1b1b1b;} .lgd i {display: inline-block; width: .7vw; height: .7vw; margin: 0 .3vw 0 .8vw;}
.cm {display: grid; grid-template-columns: 8vw 1fr 1fr; gap: .5vw; align-items: center; font-size: clamp(12px, .94vw, 16px); color: #1b1b1b;}
.cm .c {border-radius: .7vw; padding: 1.4vw 0; text-align: center; font-size: clamp(15px, 1.3vw, 22px); font-weight: 700; color: #111;}
.cm .c small {display: block; font-size: clamp(10px, .8vw, 13px); font-weight: 600; color: #444;}
.cm .ok {background: #CFEFF4;} .cm .no {background: #F9D5CF;} .cm .h {text-align: center; color: #55666e;}
/* data preprocessing: 7 langkah dalam grid */
.pp {display: grid; grid-template-columns: repeat(4, 1fr); gap: .7vw; margin-top: .3vw;}
.pp > div {background: rgba(255,255,255,.75); border: .12vw solid rgba(255,255,255,.95); border-radius: 1vw; padding: .8vw 1vw;}
.pp .ic {width: clamp(28px, 2.2vw, 40px); height: clamp(28px, 2.2vw, 40px); border-radius: 50%; background: #0095AE; color: #fff;
         display: flex; align-items: center; justify-content: center; font-family: "Material Symbols Rounded"; font-size: clamp(16px, 1.25vw, 22px);}
.pp .hasil {background: #0095AE !important; border-color: #0095AE !important;}
.pp .hasil .ic {background: #fff; color: #0095AE;} .pp .hasil .lg, .pp .hasil .jd, .pp .hasil .ds {color: #fff;}
.pp .lg {font-size: clamp(10px, .8vw, 13px); font-weight: 600; color: #0A6E80; margin-top: .5vw;}
.pp .jd {font-size: clamp(13px, 1.04vw, 18px); font-weight: 800; color: #111; line-height: 1.25;}
.pp .ds {font-size: clamp(11px, .85vw, 14px); color: #333; line-height: 1.45; margin-top: .2vw;}
.bdw {display: grid; grid-template-columns: 1fr 1fr; gap: 2.4vw; margin-top: .3vw;}
table.bd {width: 100%; border-collapse: collapse; font-size: clamp(11px, .88vw, 15px); margin-top: .4vw;}
table.bd th {text-align: left; color: #0A6E80; font-weight: 700; padding: .4vw .6vw; border-bottom: .12vw solid #0095AE;}
table.bd td {padding: .5vw .6vw; border-bottom: 1px solid rgba(0,0,0,.07); color: #1b1b1b;}
table.bd tr.pakai td {background: #DDF4F8; font-weight: 700;}
table.bd .sd {color: #777; font-weight: 400; font-size: .9em;}
table.bd .bdg {background: #0095AE; color: #fff; border-radius: 999px; padding: .1vw .6vw; font-size: .8em; margin-left: .3vw;}
.kes {font-size: clamp(12px, .98vw, 17px); color: #1b1b1b; line-height: 1.6; background: #DDF4F8; border-left: .3vw solid #0095AE;
       border-radius: .6vw; padding: .7vw 1vw; margin: .3vw 0 .8vw;}
.rek {display: grid; grid-template-columns: 1fr 1fr; gap: 2.4vw;}
ul.li {margin: .2vw 0 0; padding-left: 1.2vw;} ul.li li {font-size: clamp(12px, .94vw, 16px); color: #1b1b1b; line-height: 1.5; margin-bottom: .35vw;}
[data-testid="stPlotlyChart"] .nsdrag, [data-testid="stPlotlyChart"] .ndrag, [data-testid="stPlotlyChart"] .sdrag {pointer-events: none !important;}   /* label faktor/wilayah tidak bisa ditarik naik-turun; zoom kotak tetap bisa */
</style>""")
aktif = S.beh_tab.lower()
st.html(f"<style>.st-key-tab_{aktif} button {{background: {TEAL} !important; border-color: {TEAL} !important;}} .st-key-tab_{aktif} button p {{color: #fff !important;}}</style>")

# --- judul + navigasi (sama dengan Market Overview dan Hotel Finder)
kt, kn = st.columns([38, 62], vertical_alignment="center")
kt.html('<div class="judul">Insights</div>')
for col, (k, p, lb) in zip(kn.columns(4, gap="small"), NAV):
    with col.container(key=f"nav_{k}"):
        st.page_link(p, label=lb)

# --- baris 1: metodologi (5 langkah; klik satu langkah untuk membuka rinciannya di bawah)
HU = '<a href="https://doi.org/10.1080/13683500.2020.1810211" target="_blank">Hu &amp; Yang, 2021</a>'
SM = '<a href="https://doi.org/10.1007/s00355-018-1132-6" target="_blank">Seth &amp; McGillivray, 2018</a>'
n_wil = sum(k.startswith("Wilayah") for k in REG["efek"])
LANGKAH = [
    ("Pengumpulan data", f"Scraping Booking.com: hasil pencarian per wilayah dan halaman detail per hotel.", f"{num(ALUR['detail'])} hotel + data harga"),
    ("Data preprocessing", "Menggabungkan kedua sumber, membersihkan data, dan menyiapkan fitur untuk model.",
     f"{num(M['n_hotel'])} hotel × {M['n_kolom']} kolom"),
    ("Eksplorasi data", "Membandingkan sebaran harga, rating, dan fasilitas antarwilayah untuk mencari pola awal.", "Halaman Market Overview"),
    ("Pemodelan", f"Model A memperkirakan harga wajar; model B memperkirakan peluang rating ≥ {dec(M['batas_rating'], 1)}.",
     f"R² {dec(REG['r2_uji'])} · AUC {dec(KLS['auc_uji'])}"),
    (NAMA_SKOR, "Menggabungkan hasil kedua model menjadi satu skor 0–100 untuk tiap hotel.", "Halaman Hotel Finder"),
]
BD = M["banding"]


def alasan(jenis, metrik):
    pakai = BD["terpilih"][jenis]
    r = {x["model"]: x for x in BD[jenis]}
    lain = [x for x in BD[jenis] if x["model"] != pakai]
    banding = ", ".join(f'{x["model"]} {dec(x["cv"], 2)}' for x in lain)
    setara = any(abs(x["cv"] - r[pakai]["cv"]) < BD["toleransi"] for x in lain)
    hasil = ("hasilnya hampir sama, jadi dipilih yang paling sederhana dan koefisiennya mudah dipahami" if setara
             else "hasilnya paling tinggi, dan koefisiennya juga mudah dipahami")
    return (f"Dibandingkan dengan {' dan '.join(x['model'] for x in lain)} lewat validasi silang di data latih: "
            f"{metrik} {pakai.lower()} {dec(r[pakai]['cv'], 2)} ({banding}). Karena {hasil}.")


RINCI = {  # langkah -> daftar kotak (ikon, judul, isi); kotak terakhir boleh ditandai sebagai "hasil"
    1: [("travel_explore", "Sumber", "Booking.com, diambil dengan web scraping menggunakan ekstensi Web Scraper di halaman hasil pencarian dan Python untuk halaman detail hotel pada 9 September 2026."),
        ("search", "Halaman hasil pencarian", f"Dicari per wilayah untuk menginap 24–25 Des 2026, 1 kamar, 2 dewasa (±{num(ALUR['listing'])} hotel). "
                                             "Isinya harga, harga sebelum diskon, rating, jumlah ulasan, sarapan, dan pembatalan."),
        ("description", "Halaman detail hotel", f"{num(ALUR['detail'])} hotel. Isinya alamat, koordinat, daftar fasilitas lengkap, info kamar, dan kebijakan menginap.")],
    2: [("merge", "Penggabungan data", f"Data detail ({num(ALUR['detail'])} hotel) jadi sumber utama, dilengkapi harga dan rating dari hasil pencarian. "
                                       f"Keduanya dicocokkan lewat URL hotel; {num(ALUR['tambahan'])} hotel yang hanya ada di hasil pencarian ikut ditambahkan."),
        ("location_on", "Penyeragaman wilayah", f"Nama lokasi disesuaikan dengan daftar {M['n_wilayah']} kota pada filter Booking.com, "
                                                "supaya setiap hotel masuk tepat satu wilayah."),
        ("delete", "Hapus data tidak lengkap", f"{num(ALUR['dihapus'])} hotel tanpa harga atau tanpa info kamar dihapus, karena tidak bisa dibandingkan."),
        ("edit_note", "Isi nilai kosong", f"{num(M['n_hotel'] - M['n_model'])} hotel yang belum punya rating diberi jumlah ulasan 0. "
                                          "Hotel di Sidemen yang tidak menampilkan info diskon dianggap tidak diskon."),
        ("view_column", "Seleksi kolom", "Kolom yang banyak kosong atau tidak dipakai (bintang, jarak ke pantai dan pusat kota, skor lokasi, promo, "
                                         f"info ketersediaan) dihapus, sehingga tersisa {M['n_kolom']} kolom."),
        ("auto_awesome", "Pembuatan fitur", "Teks fasilitas diubah menjadi penanda Ya/Tidak (private pool, kolam renang, spa, fitness, restoran, bar) "
                                            "dan tipe villa. Harga dan jumlah ulasan diubah ke skala log karena sebarannya sangat miring."),
        ("call_split", "Pembagian data", f"{num(M['n_model'])} hotel berating dibagi acak {num(M['n_latih'])} data latih dan {num(M['n_uji'])} data uji (80 : 20). "
                                         "Untuk model B, fitur distandarkan agar pengaruhnya bisa dibandingkan."),
        ("task_alt", f"{num(M['n_hotel'])} hotel × {M['n_kolom']} kolom", f"{num(M['n_model'])} hotel berating siap dimodelkan.", "hasil")],
    3: [("map", "Sebaran lokasi", "Peta titik tiap hotel, diwarnai menurut harga atau rating, untuk melihat wilayah yang padat dan yang mahal."),
        ("bar_chart", "Distribusi harga", "Histogram harga per malam. Rata-rata jauh di atas median, artinya sebaran harga miring ke kanan; "
                                          "ini alasan harga diubah ke skala log sebelum dimodelkan."),
        ("compare_arrows", "Perbandingan antarwilayah", "Median dan rentang Q1–Q3 harga serta rating di tiap wilayah, untuk melihat seberapa besar pengaruh lokasi."),
        ("checklist", "Fasilitas", "Persentase hotel yang punya sarapan, kolam renang, beachfront, dan fasilitas lain di tiap wilayah.")],
    4: [("trending_up", "Model A · Regresi", f"Memperkirakan <b>harga wajar</b> dari log harga dengan regresi linear. Hasilnya dipakai untuk menilai apakah "
                                                    "sebuah hotel lebih murah atau lebih mahal dari seharusnya."),
        ("tune", "Fitur model A", f"Rating, jumlah ulasan (log), jumlah fasilitas, beachfront, sarapan, diskon, villa, private pool, kolam renang, "
                                   f"fitness, restoran, dan {n_wil} wilayah (pembanding: {M['pembanding']})."),
        ("fact_check", "Evaluasi model A", f"R² {dec(REG['r2_latih'])} di data latih dan {dec(REG['r2_uji'])} di data uji. Selisihnya kecil, jadi model tidak overfitting; "
                                           f"prediksi rata-rata meleset sekitar ×{dec(np.exp(REG['rmse_log']), 1)}."),
        ("help", f"Kenapa {BD['terpilih']['regresi'].lower()}?", alasan("regresi", "R²")),
        ("military_tech", "Model B · Klasifikasi", f"Memperkirakan <b>peluang rating ≥ {dec(M['batas_rating'], 1)}</b> dengan algoritma regresi logistik. "
                                                        f"Batas ini dipilih karena membagi hotel hampir sama rata ({dec(KLS['base_rate'] * 100, 0)}% di atasnya)."),
        ("tune", "Fitur model B", "Harga (log), jumlah ulasan (log), jumlah fasilitas, beachfront, sarapan, pembatalan gratis, diskon, kolam renang, "
                                  "private pool, spa, fitness, restoran, bar, dan wilayah. Fitur distandarkan dan diberi regularisasi L2."),
        ("fact_check", "Evaluasi model B", f"AUC {dec(KLS['auc_latih'])} di data latih dan {dec(KLS['auc_uji'])} di data uji; "
                                           f"akurasi {dec(KLS['akurasi_uji'] * 100, 0)}% di data uji."),
        ("help", f"Kenapa {BD['terpilih']['klasifikasi'].lower()}?", alasan("klasifikasi", "AUC"))],
    5: [("functions", "Rumus", "Skor = 100 × (0,5 × P<sub>harga</sub> + 0,5 × P<sub>rating</sub>), dibulatkan ke bilangan bulat 0–100."),
        ("sell", "P<sub>harga</sub>", "Posisi hotel (0–1) jika semua hotel diurutkan dari yang harganya paling jauh di bawah harga wajar model A. "
                                      "Makin mendekati 1, makin murah untuk kualitasnya."),
        ("star", "P<sub>rating</sub>", f"Peluang hotel mendapat rating ≥ {dec(M['batas_rating'], 1)} menurut model B (0–1)."),
        ("balance", "Kenapa bobot 50 : 50?", f"Tamu menilai value dari kualitas dibanding harga ({HU}). Karena belum ada studi yang menentukan mana yang lebih penting, "
                                             f"keduanya diberi bobot sama ({SM}). Saat bobot digeser ke 40 : 60 atau 60 : 40, urutan hotel tetap hampir sama."),
        ("redeem", "Kategori", "Skor ≥ 70: Santa's Pick · 50–69: Worth a Look · di bawah 50: Think Twice.")],
}
JUDUL_RINCI = {1: "Rincian Pengumpulan Data", 2: "Rincian Data Preprocessing", 3: "Rincian Eksplorasi Data", 4: "Rincian Pemodelan", 5: f"Rincian {NAMA_SKOR}"}
AWAL = 2   # langkah yang terbuka saat halaman dibuka


def kotak(no, i, item):
    ic, jd, ds = item[:3]
    hasil = len(item) > 3
    return (f'<div class="{"hasil" if hasil else ""}"><div class="ic">{ic}</div><div class="lg">{"Hasil" if hasil else f"{no}.{i}"}</div>'
            f'<div class="jd">{jd}</div><div class="ds">{ds}</div></div>')


with st.container(key="card_metode"):
    LANGKAH_NO = range(1, len(LANGKAH) + 1)
    radio = "".join(f'<input type="radio" name="met" id="met{i}" class="mr"{" checked" if i == AWAL else ""}>' for i in LANGKAH_NO)
    kartu = "".join(f'<label for="met{i}" class="lk"><div class="no">{i}</div><div class="jd">{jd}</div><div class="ds">{ds}</div>'
                    f'<div class="out">{out}</div></label>' for i, (jd, ds, out) in enumerate(LANGKAH, 1))
    panel = "".join(f'<div class="pnl p{i}"><div class="subj"><span>Langkah {i}</span>{JUDUL_RINCI[i]}</div>'
                    f'<div class="pp" style="grid-template-columns: repeat({len(RINCI[i]) if len(RINCI[i]) <= 5 else 4}, 1fr)">'
                    + "".join(kotak(i, j, it) for j, it in enumerate(RINCI[i], 1)) + "</div></div>" for i in LANGKAH_NO)
    st.html('<div class="met"><div class="ct">Metodologi <span class="hint">· klik salah satu langkah untuk melihat rinciannya</span></div>'
            + radio + f'<div class="alur">{kartu}</div>{panel}</div>')

# --- baris 2: kondisi data + catatan data
kd, kc = st.columns([1.3, 1], gap="small")
with kd.container(key="card_data", height="stretch"):
    st.html('<div class="ct">Kondisi Data</div><div class="minis">'
            f'<div class="mini"><div class="kl">Ukuran dataset</div><div class="kv">{num(M["n_hotel"])} × {M["n_kolom"]}</div><div class="ks">hotel × kolom, {M["n_wilayah"]} wilayah</div></div>'
            f'<div class="mini"><div class="kl">Siap dimodelkan</div><div class="kv">{num(M["n_model"])}</div><div class="ks">{pct(M["n_model"] / M["n_hotel"], 1)} hotel sudah punya rating</div></div>'
            f'<div class="mini"><div class="kl">Data latih / uji</div><div class="kv">{num(M["n_latih"])} / {num(M["n_uji"])}</div><div class="ks">pembagian acak 80 : 20</div></div></div>')
    st.html('<div class="sb">% data kosong per kolom</div>')
    kosong = dict(list(M["kosong"].items())[:10])
    fig = bar_efek(kosong, lambda v: dec(v, 1) + "%", 240, warna_tunggal=MERAH)
    fig.update_layout(margin=dict(r=45))   # ruang untuk label persen di ujung batang
    st.plotly_chart(fig, width="stretch", config=CFG, key="pl_kosong")
    st.html('<div class="kc">Sebagian besar kosong bersifat wajar: <i>harga_asli_rp</i> hanya terisi kalau hotel sedang diskon, '
            'dan <i>rating_skor</i> kosong untuk hotel yang belum punya ulasan. '
            'Harga, koordinat, wilayah, sarapan, pembatalan, dan diskon terisi 100%.</div>')

with kc.container(key="card_catatan", height="stretch"):
    st.html('<div class="ct">Catatan Data</div><ul class="li">'
            '<li>Harga yang dipakai adalah kamar termurah untuk 1 kamar, 2 dewasa, pada satu tanggal menginap (24–25 Des 2026, musim ramai). '
            'Belum ada luas kamar, tipe kamar mewah, atau bintang hotel.</li>'
            f'<li>Daftar {M["n_wilayah"]} wilayah mengikuti filter Booking.com pada satu tanggal; Tanah Lot dan Tabanan digabung ke Canggu karena tidak ada di daftar itu.</li>'
            f'<li>{num(ALUR["dihapus"])} hotel dihapus karena harga atau info kamarnya tidak tersedia; {num(M["n_hotel"] - M["n_model"])} hotel tanpa rating tidak ikut dimodelkan.</li>'
            '<li>Harga diambil pada 9 September 2026, jauh sebelum tanggal menginap. Menjelang libur Natal harga cenderung naik, '
            'jadi harga di Booking.com saat ini bisa berbeda (umumnya lebih mahal) dari harga di dashboard.</li>'
            '<li>Clustering sempat diuji untuk mengelompokkan hotel, tetapi tidak dilanjutkan karena kelompok yang terbentuk tidak terpisah dengan jelas.</li>'
            '</ul>')

# --- baris 3a: perbandingan model (model terbaik yang dipakai untuk Value Score)
def tabel_banding(jenis, metrik, akurasi=False):
    kepala = f"<tr><th>Model</th><th>{metrik} validasi silang</th><th>{metrik} data uji</th>" + ("<th>Akurasi uji</th>" if akurasi else "") + "</tr>"
    baris = "".join(
        f'<tr class="{"pakai" if r["model"] == BD["terpilih"][jenis] else ""}"><td>{r["model"]}'
        + (' <span class="bdg">Dipakai</span>' if r["model"] == BD["terpilih"][jenis] else "")
        + f'</td><td>{dec(r["cv"], 3)} <span class="sd">± {dec(r["cv_sd"], 3)}</span></td><td>{dec(r["uji"], 3)}</td>'
        + (f'<td>{pct(r["akurasi"])}</td>' if akurasi else "") + "</tr>" for r in BD[jenis])
    return f'<table class="bd">{kepala}{baris}</table>'


with st.container(key="card_banding"):
    st.html('<div class="ct">Perbandingan Model</div><div class="bdw">'
            f'<div><div class="sb">A · Regresi harga wajar</div>{tabel_banding("regresi", "R²")}</div>'
            f'<div><div class="sb">B · Klasifikasi rating ≥ {dec(M["batas_rating"], 1)}</div>{tabel_banding("klasifikasi", "AUC", True)}</div></div>'
            f'<div class="kc">Model dipilih dari skor validasi silang (5-fold × 3 ulangan) di data latih; data uji hanya dipakai untuk pengecekan akhir. '
            f'Jika selisih skornya kurang dari {dec(BD["toleransi"], 2)}, dipilih model yang lebih sederhana karena hasilnya lebih mudah dipahami.</div>')

# --- baris 3: modeling (tab A / B)
with st.container(key="card_model"):
    t1, t2, t3 = st.columns([2.2, 2.2, 3], vertical_alignment="center", gap="small")
    t1.button("A · Regresi Harga Wajar", key="tab_a", on_click=set_tab, args=("A",), width="stretch")
    t2.button(f"B · Klasifikasi Rating ≥ {dec(M['batas_rating'], 1)}", key="tab_b", on_click=set_tab, args=("B",), width="stretch")
    if S.beh_tab == "A":
        t3.html(f'<span class="pil">R² data uji = {dec(REG["r2_uji"])}</span>')
        l, r = st.columns(2, gap="medium")
        with l:
            st.html('<div class="ct">Harga Aktual vs Harga Wajar (juta Rp, skala log)</div>')
            p = load_pred()
            fig = go.Figure()
            for nama_set, warna, op in (("latih", "#9FC9D2", .35), ("uji", TEAL, .8)):
                q = p[p.set == nama_set]
                fig.add_trace(go.Scatter(x=q.aktual / 1e6, y=q.prediksi / 1e6, mode="markers", name=f"data {nama_set}",
                                         marker=dict(size=5, color=warna, opacity=op), hovertext=q.nama + " · " + q.lokasi,
                                         hovertemplate="%{hovertext}<br>Aktual Rp%{x:.2f} jt<br>Harga wajar Rp%{y:.2f} jt<extra></extra>"))
            fig.add_trace(go.Scatter(x=[.1, 30], y=[.1, 30], mode="lines", line=dict(color=MERAH, dash="dash", width=1.5), hoverinfo="skip"))
            ticks = dict(type="log", tickvals=[.2, .5, 1, 2, 5, 10, 20], ticktext=["0,2", "0,5", "1", "2", "5", "10", "20"], gridcolor="rgba(0,0,0,.08)")
            fig.update_xaxes(title="Harga aktual", **ticks)
            fig.update_yaxes(title="Harga wajar (prediksi model)", **ticks)
            st.plotly_chart(grafik(fig, 360), width="stretch", config=CFG, key="pl_scatter")
            st.html(f'<div class="kc">Titik biru tua = data uji, biru muda = data latih. Garis putus-putus: harga aktual sama dengan harga wajar; '
                    f'titik di atas garis berarti hotel lebih murah dari harga wajarnya. R² latih {dec(REG["r2_latih"])}, R² uji {dec(REG["r2_uji"])}; '
                    f'rata-rata prediksi meleset sekitar ×{dec(np.exp(REG["rmse_log"]), 1)} dari harga aktual.</div>')
        with r:
            st.html('<div class="ct">Pengaruh Faktor pada Harga (%), faktor lain tetap</div>'
                    f'<div class="lgd"><i style="background:{TEAL}"></i>menaikkan<i style="background:{MERAH}"></i>menurunkan</div>')
            ef = REG["efek"]
            fitur = {k: v for k, v in ef.items() if not k.startswith("Wilayah")}
            wil = sorted(((k, v) for k, v in ef.items() if k.startswith("Wilayah")), key=lambda kv: kv[1])
            pilihan = {**fitur, **dict(wil[-3:]), **dict(wil[:1])}   # semua fitur + 3 wilayah termahal + 1 termurah
            st.plotly_chart(bar_efek({k: (np.exp(v) - 1) * 100 for k, v in pilihan.items()}, lambda v: f"{v:+.0f}%".replace("-", "−")),
                            width="stretch", config=CFG, key="pl_efek")
            st.html(f'<div class="kc">Persen = perubahan harga yang berkaitan dengan faktor itu, dengan faktor lain tetap. Wilayah dibandingkan dengan '
                    f'{M["pembanding"]}. Ini hubungan dalam data, bukan sebab-akibat.</div>')
    else:
        cm = KLS["cm"]
        t3.html(f'<span class="pil">AUC data uji = {dec(KLS["auc_uji"])}</span>')
        l, r = st.columns(2, gap="medium")
        with l:
            st.html(f'<div class="ct">Confusion Matrix (data uji, {num(M["n_uji"])} hotel)</div>')
            st.html(f'<div class="cm"><span></span><span class="h">Prediksi: di bawah {dec(M["batas_rating"], 1)}</span><span class="h">Prediksi: ≥ {dec(M["batas_rating"], 1)}</span>'
                    f'<span>Aktual: di bawah {dec(M["batas_rating"], 1)}</span><span class="c ok">{num(cm["TN"])}<small>tebakan benar</small></span><span class="c no">{num(cm["FP"])}<small>salah tebak</small></span>'
                    f'<span>Aktual: ≥ {dec(M["batas_rating"], 1)}</span><span class="c no">{num(cm["FN"])}<small>salah tebak</small></span><span class="c ok">{num(cm["TP"])}<small>tebakan benar</small></span></div>')
            st.html(f'<div class="kc" style="margin-top:.8vw">Akurasi {pct(KLS["akurasi_uji"])}: dari {num(M["n_uji"])} hotel uji, {num(cm["TN"] + cm["TP"])} ditebak dengan benar. '
                    f'Sebagai pembanding, {pct(KLS["base_rate"])} hotel memang berating ≥ {dec(M["batas_rating"], 1)}, jadi menebak asal hanya benar sekitar separuhnya. '
                    f'AUC {dec(KLS["auc_uji"])} berarti model cukup baik membedakan hotel berating tinggi dan rendah (0,5 = menebak asal, 1 = sempurna).</div>')
        with r:
            st.html('<div class="ct">Faktor yang Memengaruhi Peluang Rating Tinggi</div>'
                    f'<div class="lgd"><i style="background:{TEAL}"></i>menaikkan peluang<i style="background:{MERAH}"></i>menurunkan peluang</div>')
            top = dict(sorted(KLS["pengaruh"].items(), key=lambda kv: -abs(kv[1]))[:12])
            st.plotly_chart(bar_efek(top, lambda v: f"{v:+.2f}".replace(".", ",").replace("-", "−")), width="stretch",
                            config=CFG, key="pl_impb")
            st.html(f'<div class="kc">12 faktor dengan pengaruh terbesar. Angka = koefisien regresi logistik dari data yang sudah distandarkan, '
                    f'jadi besarnya bisa dibandingkan antarfaktor. Wilayah dibandingkan dengan {M["pembanding"]}.</div>')

# --- baris 4: key insights + batasan model
H, _ = load()
w = H.groupby("lokasi").agg(n=("id_hotel", "size"), med=("harga_rp", "median"), rat=("rating_skor", "mean"))
kl = H[H.lokasi.isin(["Kuta", "Legian"])].rating_skor.dropna()
tenang = ["Sidemen", "Munduk", "Tegalalang"]
ef, pg_ = REG["efek"], KLS["pengaruh"]
naik = lambda k: f"{(np.exp(ef[k]) - 1) * 100:+.0f}%".replace("-", "−")
wil_h = sorted(((k.split(": ")[1], v) for k, v in ef.items() if k.startswith("Wilayah")), key=lambda kv: -kv[1])
wil_r = [k.split(": ")[1] for k, v in sorted(pg_.items(), key=lambda kv: -kv[1]) if k.startswith("Wilayah")][:3]
i1, i2 = st.columns([1.3, 1], gap="small")
with i1.container(key="card_insight", height="stretch"):
    st.html('<div class="ct">Key Insights</div><ul class="li">'
            f'<li><b>Lokasi paling menentukan harga.</b> Median harga di Uluwatu sekitar {dec(w.med["Uluwatu"] / w.med["Kuta"], 1)}× Kuta. '
            f'Dengan fasilitas dan rating yang sama pun, model A menunjukkan hotel di {wil_h[0][0]} sekitar {(np.exp(wil_h[0][1]) - 1) * 100:.0f}% '
            f'lebih mahal daripada di {M["pembanding"]}.</li>'
            f'<li><b>Fasilitas pembeda menaikkan tarif.</b> Tipe villa ({naik("Tipe villa")}), beachfront ({naik("Beachfront")}), fitness ({naik("Fitness")}), '
            f'private pool ({naik("Private pool")}), dan sarapan ({naik("Sarapan")}) berkaitan dengan harga yang lebih tinggi.</li>'
            f'<li><b>Murah belum tentu memuaskan.</b> Di Kuta dan Legian hanya sekitar {(kl >= M["batas_rating"]).mean() * 100:.0f}% hotel yang meraih rating '
            f'≥ {dec(M["batas_rating"], 1)}. Model B juga menunjukkan harga adalah faktor terkuat untuk peluang rating tinggi.</li>'
            f'<li><b>Wilayah tenang paling dihargai tamu.</b> {", ".join(tenang[:2])}, dan {tenang[2]} mencatat rata-rata rating '
            f'{dec(w.rat[tenang].min(), 1)}–{dec(w.rat[tenang].max(), 1)}. Dengan faktor lain sama, peluang rating tinggi juga lebih besar di '
            f'{", ".join(wil_r[:2])}, dan {wil_r[2]}.</li>'
            '<li><b>Fasilitas mewah tidak otomatis menaikkan rating.</b> Jumlah fasilitas dan jumlah ulasan berkaitan dengan rating yang lebih tinggi, '
            'tetapi kolam renang atau beachfront tidak. Tamu menilai apakah pengalamannya sepadan dengan harga yang dibayar.</li></ul>')
with i2.container(key="card_batas", height="stretch"):
    st.html('<div class="ct">Batasan Model</div><ul class="li">'
            f'<li>Model harga menjelaskan sekitar {REG["r2_uji"] * 100:.0f}% variasi harga di data uji; prediksi bisa meleset sekitar ×{dec(np.exp(REG["rmse_log"]), 1)}.</li>'
            '<li>Model dilatih dari satu tanggal menginap di musim ramai, jadi belum tentu berlaku untuk tanggal lain.</li>'
            '<li>Wilayah dengan kurang dari 15 hotel (misalnya Sidemen, Balian, Tampaksiring) hasilnya kurang andal.</li>'
            '<li>Pengembangan: data beberapa periode, analisis teks ulasan, dan model non-linear.</li></ul>')

# --- baris 5: kesimpulan & rekomendasi (penutup halaman)
KESIMPULAN = ("Lokasi adalah faktor terbesar yang menentukan harga hotel di Bali saat Natal, tetapi harga yang mahal belum tentu sepadan dengan kualitasnya. "
              "Hotel yang paling worth it justru banyak ditemukan di wilayah yang lebih tenang, sehingga Value Score membantu wisatawan "
              "menemukan pilihan yang sepadan tanpa harus membayar paling mahal.")
REK_TAMU = [
    ("Mau pantai dan sunset?", f"Uluwatu atau Nusa Dua, siapkan budget di atas Rp1 jt per malam (median Rp{dec(w.med['Uluwatu'] / 1e6, 1)} jt dan Rp{dec(w.med['Nusa Dua'] / 1e6, 1)} jt)."),
    ("Mau tenang dan dekat alam?", "Sidemen, Munduk, atau Tegalalang, wilayah dengan rating tertinggi di Bali."),
    ("Budget terbatas?", f"Nusa Penida atau Amed, median sekitar Rp{round(w.med['Nusa Penida'], -4) / 1e3:.0f}–{round(w.med['Amed'], -4) / 1e3:.0f} ribu dengan rating rata-rata di atas 8."),
    ("Bingung memilih?", "Buka Hotel Finder dan mulai dari hotel berlabel Santa's Pick."),
]
REK_PEMILIK = [
    ("Tonjolkan fasilitas pembeda.", "Private pool, fitness, sarapan, dan tipe villa berkaitan dengan tarif yang lebih tinggi."),
    ("Jaga pengalaman sepadan harga.", "Rating naik 1 poin berkaitan dengan harga sekitar " + naik("Rating (+1 poin)").lstrip("+") + " lebih tinggi, "
                                       "jadi kualitas layanan ikut menentukan tarif."),
    ("Perbanyak ulasan tamu.", "Hotel dengan lebih banyak ulasan cenderung lebih berpeluang meraih rating tinggi."),
    ("Di wilayah ramai, bersaing lewat kualitas.", "Rating di Kuta dan Legian masih rendah, jadi layanan yang baik bisa menjadi pembeda."),
]
daftar = lambda items: '<ul class="li">' + "".join(f"<li><b>{a}</b> {b}</li>" for a, b in items) + "</ul>"
with st.container(key="card_kesimpulan"):
    st.html(f'<div class="ct">Kesimpulan &amp; Rekomendasi</div><div class="kes">{KESIMPULAN}</div>'
            f'<div class="rek"><div><div class="sb">Untuk wisatawan</div>{daftar(REK_TAMU)}</div>'
            f'<div><div class="sb">Untuk pemilik hotel</div>{daftar(REK_PEMILIK)}</div></div>')
