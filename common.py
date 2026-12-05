import pandas as pd
import plotly.io as pio
import streamlit as st
import math
import json

FONT = "Plus Jakarta Sans"
pio.templates["bali"] = pio.templates["plotly_white"]
pio.templates["bali"].layout.font = dict(family=f"{FONT}, sans-serif", size=13, color="#1b1b1b")
pio.templates.default = "bali"   # semua grafik Plotly ikut font dashboard

# ============ IDENTITAS KELOMPOK (dipakai di sidebar dan di Home) ============
KELOMPOK = "Kelompok 4"       # isi nomor/nama kelompok, mis. "Kelompok 4"; kosongkan kalau tidak perlu
MATKUL = "STA1381 Pengantar Sains Data"
DOSEN = "Dr. Septian Rahardiantoro, S.Stat, M.Si"          # isi nama dosen; kalau dikosongkan, barisnya tidak ditampilkan
ANGGOTA = [  # (nama lengkap, NIM, file foto di folder static/)
    ("Intan Aisa", "M0401241059", "tim_intan.jpg"),
    ("Edlyn Aisha Maharani", "M0401241007", "tim_edlyn.jpg"),
    ("Jasmine Ramya Yoliezha", "M0401241077", "tim_jasmine.jpg"),
    ("Muhammad Khayruhanif", "M0401241058", "tim_hanif.jpg"),
    ("Darren Nathanael Heryanto", "M0401241063", "tim_darren.jpg"),
    ("Lutfiatun Nisa", "X1004261006", "tim_lutfi.jpg"),
]
SUMBER = "Data: Booking.com · diambil 9 Sep 2026"
# ============================================================================

MIN_N = 15  # wilayah dengan hotel < MIN_N: median/rata-rata tidak andal, tidak dipakai di headline
MERAH, TEAL = "#9F0909", "#0A8598"
SKALA_HARGA = ["#84E2EF", TEAL, MERAH]  # murah -> mahal
SKALA_RATING = ["#84E2EF", TEAL, "#053B45"]
KPI = dict(delta_color="off", delta_arrow="off", border=True)

def rp(x): return f"Rp{x / 1e3:.0f}rb" if x < 1e6 else f"Rp{x / 1e6:.2f}jt".replace(".", ",")  # Rp580rb / Rp1,25jt
def num(x): return f"{x:,.0f}".replace(",", ".")


@st.cache_data
def load():
    h, f = pd.read_csv("data/hotel.csv"), pd.read_csv("data/fasilitas.csv")
    assert not h.empty and h.id_hotel.is_unique, "hotel.csv kosong atau id_hotel ganda"
    return h, f


def filtered():
    """Hotel setelah filter global. Filter minimum di ujung terlonggar dianggap mati, jadi hotel tanpa rating/ulasan tetap ikut."""
    h, s = load()[0], st.session_state
    lo, hi = s.f_harga
    ok = h.lokasi.isin(s.f_lokasi) & h.harga_rp.between(round(lo * 1e6), round(hi * 1e6))  # round: hindari selisih desimal 1.1*1e6
    if s.f_rating > math.floor(h.rating_skor.min()):
        ok &= h.rating_skor >= s.f_rating
    if s.f_ulasan > 0:
        ok &= h.jumlah_ulasan >= s.f_ulasan
    return h[ok]


def per_wilayah(v):
    return v.groupby("lokasi").agg(n=("id_hotel", "size"), harga=("harga_rp", "median"),
                                   rating=("rating_skor", "mean"), lat=("latitude", "mean"),
                                   lon=("longitude", "mean")).reset_index()

LEAFLET = "https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet"  # + .min.css / .min.js


def warna(t, stops):  # t 0..1 -> hex, interpolasi antar warna
    t = min(max(t, 0), 1) * (len(stops) - 1)
    i = min(int(t), len(stops) - 2)
    a, b = [[int(c[k:k + 2], 16) for k in (1, 3, 5)] for c in stops[i:i + 2]]
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * (t - i)) for x, y in zip(a, b))


def peta(titik, tinggi=260, zoom=15, pin=True, legenda=None, leaflet=LEAFLET):
    """Peta Leaflet (ubin raster OpenStreetMap, cadangan Esri) untuk st.iframe: tanpa WebGL, ringan.
    titik: [{lat, lon, tip, r, c}]. pin=True -> jarum biru; False -> gelembung berwarna c, jari-jari r.
    legenda: (teks_kiri, teks_kanan, [warna...]), atau {"judul": str, "kelas": [(warna, label), ...]}, atau None."""
    lg = ""
    if isinstance(legenda, dict):   # legenda kelas: kotak warna + label per kelas, dengan judul
        baris = "".join(f'<div class="kl"><i style="background:{c}"></i>{t}</div>' for c, t in legenda["kelas"])
        lg = f'<div class="lgd"><b>{legenda["judul"]}</b>{baris}</div>'
    elif legenda:
        a, b, cs = legenda
        lg = (f'<div class="lgd"><div class="bar" style="background:linear-gradient(90deg,{",".join(cs)})"></div>'
              f'<div class="lg2"><span>{a}</span><span>{b}</span></div></div>')
    return """<!doctype html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="__L__.min.css"><link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;700&display=swap"><script src="__L__.min.js"></script>
<style>html,body,#m{height:100%;margin:0;background:#e6eef0}
.lgd{position:absolute;left:8px;bottom:22px;z-index:999;background:rgba(255,255,255,.92);border-radius:8px;padding:6px 9px;font:12px/1.35 'Plus Jakarta Sans',sans-serif;color:#111}
.bar{height:8px;width:140px;border-radius:4px;margin:3px 0}.lg2{display:flex;justify-content:space-between}
.lgd b{display:block;margin-bottom:3px}.kl{display:flex;align-items:center;gap:6px}.kl i{width:11px;height:11px;border-radius:50%;display:inline-block}</style></head>
<body><div id="m"></div>__LG__<script>
var D=__D__, PIN=__PIN__, pts=[];
var map=L.map('m',{scrollWheelZoom:false,preferCanvas:true});
var osm=L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{maxZoom:19,attribution:'&copy; OpenStreetMap contributors'}).addTo(map), gagal=0;
osm.on('tileerror',function(){if(++gagal==3){map.removeLayer(osm);L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}',{maxZoom:19,attribution:'Tiles &copy; Esri'}).addTo(map);}});
D.forEach(function(d){var ll=[d.lat,d.lon];pts.push(ll);
 if(PIN){L.marker(ll,{icon:L.divIcon({className:'',iconSize:[30,42],iconAnchor:[15,41],html:'<svg width="30" height="42" viewBox="0 0 30 42"><path d="M15 1C7 1 1 7 1 15c0 10.5 14 26 14 26s14-15.5 14-26C29 7 23 1 15 1z" fill="#0095AE" stroke="#fff" stroke-width="2"/><circle cx="15" cy="15" r="5.5" fill="#fff"/></svg>'})}).addTo(map);}
 else{L.circleMarker(ll,{radius:d.r,color:'#fff',weight:d.r<6?.6:1.5,fillColor:d.c,fillOpacity:.85}).bindTooltip(d.tip,{sticky:true}).addTo(map);}});
if(PIN){map.setView(pts[0],__Z__);}else{map.fitBounds(L.latLngBounds(pts),{padding:[28,28],maxZoom:11});}
</script></body></html>""".replace("__L__", leaflet).replace("__LG__", lg).replace("__D__", json.dumps(titik)).replace("__PIN__", "true" if pin else "false").replace("__Z__", str(zoom))