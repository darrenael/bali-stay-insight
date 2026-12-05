import math
import streamlit as st
from common import ANGGOTA, DOSEN, MATKUL, SUMBER, load

st.set_page_config(page_title="Bali Stay Insight", page_icon=":material/hotel:", layout="wide", initial_sidebar_state="locked")
pg = st.navigation([
    st.Page("app_pages/home.py", title="Home", icon=":material/home:", default=True),
    st.Page("app_pages/eksplorasi.py", title="Market Overview", icon=":material/map:"),
    st.Page("app_pages/detail.py", title="Hotel Finder", icon=":material/hotel:"),
    st.Page("app_pages/behind.py", title="Insights", icon=":material/science:"),
    st.Page("app_pages/about.py", title="About", icon=":material/info:"),   # halaman paralel, dibuka dari sidebar / Home
], position="hidden")

# identitas kelompok (MATKUL, DOSEN, ANGGOTA, SUMBER) diatur di common.py

SB_ATAS = 205 #x dari atas sidebar sampai teks "Dashboard hotel Bali" (di bawah judul PNG); atur kalau kurang pas
S = st.session_state
KEYS = ("f_harga", "f_rating", "f_ulasan")

SB_CSS = """<style>
[data-testid="stSidebar"] {background: linear-gradient(#88E1F4 73%, #CFF6FF) !important;}
[data-testid="stSidebar"] div:has(> [data-testid="stSidebarResizeHandle"]), [data-testid="stSidebarResizeHandle"] {display: none !important;}
[data-testid="stSidebar"][data-collapsed="false"] {width: 334px !important; min-width: 334px !important; max-width: 334px !important;}
[data-testid="stSidebarContent"] {background: transparent !important; scrollbar-width: none; scrollbar-gutter: auto !important; padding-left: 24px !important; padding-right: 24px !important;}
[data-testid="stSidebarContent"]::-webkit-scrollbar {display: none;}
[data-testid="stSidebarHeader"] {position: sticky; top: 0; z-index: 5; height: 0 !important; min-height: 0 !important; padding: 0 !important; margin: 0 !important; overflow: visible; background: transparent !important; pointer-events: none;}
[data-testid="stSidebarHeader"] button {position: absolute; top: 14px; right: 14px; pointer-events: auto;}
[data-testid="stSidebarUserContent"] {padding-top: 0 !important;}
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {gap: .35rem;}
.logo {display: block; width: 100%; margin: 18px 0 4px;}
.sbsub {font-size: 14.77px; font-weight: 700; color: #0A3D4D;}
.fl {font-size: 14.77px; font-weight: 700; color: #0A3D4D; border-bottom: 1px solid #0A3D4D; padding-bottom: 2px; margin: 10px 0 2px;}
.ends {display: flex; justify-content: space-between; font-size: 12.24px; font-weight: 700; color: #0A3D4D; margin-top: -13px;}
.chip.plus {display: inline-block; font-size: 14.77px; font-weight: 700; color: #0A3D4D; border: 1px solid #0095AE; border-radius: 999px; padding: 2px 11px;}
.st-key-wil {background: rgba(160,245,255,.55); border-radius: 14px; padding: 12px 12px 8px;}
[class*="st-key-rm_"] button {background: #0095AE; border: none; border-radius: 999px; padding: 2px 11px; min-height: 0; width: auto;}
[class*="st-key-rm_"] button p {font-size: 14.77px; font-weight: 700; color: #fff;}
.st-key-pop button {background: transparent; border: none; padding: 0; min-height: 0; justify-content: flex-start;}
.st-key-pop button p {font-size: 12.24px; font-weight: 700; color: #0A3D4D;}
[data-testid="stSidebar"] [data-testid="stSliderThumbValue"], [data-testid="stSidebar"] [data-testid="stSliderTickBar"] {display: none !important;}
[data-testid="stSidebar"] [data-testid="stSlider"] {margin-top: -8px;}
[data-testid="stPopoverBody"] label p {font-weight: 700;}
.st-key-sb_nav {margin-top: 14px;}
.st-key-sb_nav a {background: #0095AE; border-radius: 999px; justify-content: center; padding: 6px 0;}
.st-key-sb_nav a:hover {background: #0A6E80;}
.st-key-sb_nav a p, .st-key-sb_nav a span {color: #fff !important; font-size: 14.77px; font-weight: 700;}
.idk {background: rgba(255,255,255,.55); border-radius: 14px; padding: 12px 14px; margin-top: 6px;}
.idk .t {font-size: 14.77px; font-weight: 700; color: #0A3D4D; border-bottom: 1px solid #0A3D4D; padding-bottom: 2px; margin-bottom: 6px;}
.idk .mk {font-size: 12.24px; color: #0A3D4D; line-height: 1.35; margin-bottom: 6px;}
.idk .ag {display: flex; flex-direction: column; gap: 4px;}
.idk .ag div {background: #0A6E80; color: #fff; border-radius: 8px; padding: 4px 9px; font-size: 12.24px; line-height: 1.3;}
.idk .ag b {font-weight: 700;}
.sbsrc {font-size: 11.5px; font-weight: 600; color: #0A3D4D; opacity: .8; margin: 4px 2px 12px;}
</style>"""


def bulat(x, naik):  # kelipatan 5 pada dua angka terdepan: 212rb -> 200rb, 3,4jt -> 3,5jt
    if x < 10:
        return 10 if naik else 0
    d = 10 ** (len(str(int(x))) - 2)
    return (math.ceil if naik else math.floor)(x / d / 5) * 5 * d


def grid(lo, hi, bands):  # opsi slider dengan langkah rapat di nilai kecil (data harga & ulasan miring ke kanan)
    out, x = [lo], lo
    while x < hi:
        x = round(min(x + next(s for lim, s in bands if x < lim), hi), 4)
        out.append(x)
    return out


def fmt_rp(x): return (f"Rp{x * 1000:.0f} rb" if x < 1 else f"Rp{x:g} jt").replace(".", ",")


def berapa_chip(names, lebar=250, baris=3):  # berapa chip yang muat dalam 3 baris (+ chip "+k"); lebar chip diperkirakan
    ws = [(len(t) + 2) * 8.8 + 30 for t in names]

    def muat(n):
        items = ws[:n] + ([46] if n < len(names) else [])
        b, x = 1, 0
        for w in items:
            if x and x + w > lebar:
                b, x = b + 1, 0
            x += w
        return b <= baris
    n = len(names)
    while n and not muat(n):
        n -= 1
    return n


ADA_SIDEBAR = pg.title != "Home"   # Home = landing page tanpa sidebar; halaman lain selalu punya sidebar supaya tata letaknya konsisten
if ADA_SIDEBAR:
    with st.sidebar:
        st.html(SB_CSS + '<img class="logo" src="app/static/logo2.svg">')

if pg.title in ("Market Overview", "Hotel Finder"):  # filter global, sinkron di dua halaman ini
    h = load()[0]
    lok = sorted(h.lokasi.unique())
    S.setdefault("f_lokasi", list(lok))  # default: semua wilayah, supaya KPI awal = seluruh Bali

    def toggle(r):
        s = set(S.f_lokasi)
        (s.add if S[f"w_{r}"] else s.discard)(r)
        S.f_lokasi, S.w_all = [x for x in lok if x in s], len(s) == len(lok)

    def hapus(r):
        S.f_lokasi, S[f"w_{r}"], S.w_all = [x for x in S.f_lokasi if x != r], False, False

    def semua():
        S.f_lokasi = list(lok) if S.w_all else []
        for r in lok:
            S[f"w_{r}"] = S.w_all

    harga = grid(bulat(h.harga_rp.min(), False) / 1e6, bulat(h.harga_rp.max(), True) / 1e6, [(1, .05), (3, .1), (10, .5), (1e9, 1)])
    rating = [x / 2 for x in range(math.floor(h.rating_skor.min()) * 2, 21)]
    ulasan = [int(x) for x in grid(bulat(h.jumlah_ulasan.min(), False), bulat(h.jumlah_ulasan.max(), True), [(100, 5), (500, 25), (2000, 100), (1e9, 500)])]

    with st.sidebar:
        st.html('<div class="fl">Wilayah</div>')
        with st.container(key="wil"):
            n = berapa_chip(S.f_lokasi)
            with st.container(horizontal=True, gap="small", wrap=True):
                for r in S.f_lokasi[:n]:
                    st.button(f"{r} ×", key=f"rm_{lok.index(r)}", on_click=hapus, args=(r,))
                if n < len(S.f_lokasi):
                    st.html(f'<span class="chip plus">+{len(S.f_lokasi) - n}</span>')
            if not S.f_lokasi:
                st.caption("Belum ada wilayah dipilih")
            lain = len(lok) - len(S.f_lokasi)
            with st.popover(f"{lain} wilayah lain" if lain else "Semua wilayah terpilih", width="stretch", key="pop"):
                st.checkbox("Semua wilayah", value=len(S.f_lokasi) == len(lok), key="w_all", on_change=semua)
                with st.container(height=280):
                    for r in lok:
                        st.checkbox(r, value=r in S.f_lokasi, key=f"w_{r}", on_change=toggle, args=(r,))
        st.html('<div class="fl">Rentang Harga</div>')
        hg = st.select_slider("Rentang harga", harga, value=(harga[0], harga[-1]), format_func=fmt_rp, key="f_harga", label_visibility="collapsed")
        st.html(f'<div class="ends"><span>{fmt_rp(hg[0])}</span><span>{fmt_rp(hg[1])}</span></div>')
        st.html('<div class="fl">Rating Minimum</div>')
        rt = st.select_slider("Rating minimum", rating, value=rating[0], key="f_rating", label_visibility="collapsed")  # default terlonggar = filter mati
        st.html(f'<div class="ends"><span>≥ {rt:g}</span><span>{rating[-1]:g}</span></div>'.replace(".", ","))
        st.html('<div class="fl">Ulasan Minimum</div>')
        ul = st.select_slider("Ulasan minimum", ulasan, value=ulasan[0], key="f_ulasan", label_visibility="collapsed")
        st.html(f'<div class="ends"><span>≥ {ul:,}</span><span>{ulasan[-1]:,}</span></div>'.replace(",", "."))
else:
    for k in KEYS:  # state widget hilang kalau tidak dirender; ini menjaganya antar halaman
        if k in S:
            S[k] = S[k]

if ADA_SIDEBAR:  # bagian bawah sidebar, sama di semua halaman: tombol About (atau kembali ke Home) + identitas + sumber data
    with st.sidebar:
        with st.container(key="sb_nav"):
            if pg.title == "About":
                st.page_link("app_pages/home.py", label="Kembali ke Home", icon=":material/arrow_back:", width="stretch")
            else:
                st.page_link("app_pages/about.py", label="About the Project", icon=":material/info:", width="stretch")
        dosen = f"<br><b>Dosen:</b> {DOSEN}" if DOSEN else ""
        st.html('<div class="idk"><div class="t">Identitas Kelompok</div>'
                f'<div class="mk"><b>Mata kuliah:</b> {MATKUL}{dosen}</div><div class="ag">'
                + "".join(f"<div><b>{n}</b> · {nim}</div>" for n, nim, *_ in ANGGOTA)
                + f'</div></div><div class="sbsrc">{SUMBER}</div>')
# --- transisi antar halaman
#     masuk : tiap blok/kartu muncul pelan (fade + geser ke atas), kolom kanan menyusul sedikit lebih lambat
#     keluar: saat tombol navigasi diklik, isi halaman memudar dulu sebelum pindah
#     hover : kartu terangkat sedikit dengan bayangan lembut
KARTU = ['[class*="st-key-card"]', '[class*="st-key-kartu"]', ".spek", ".bawah-kotak", ".kpi", ".mini", ".lk"]
st.html("""<style>
@keyframes muncul {from {opacity: 0; transform: translateY(14px);} to {opacity: 1; transform: none;}}
[data-testid="stMain"] [class*="st-key-nav_"] a {border-radius: 999px !important; padding: .55vw 0 !important;}
[data-testid="stMain"] [class*="st-key-nav_"] a p {line-height: 2 !important;}
[data-testid="stMainBlockContainer"] > div > [data-testid="stVerticalBlock"] > * {animation: muncul .5s cubic-bezier(.2,.7,.2,1) backwards;}
[data-testid="stMainBlockContainer"] > div > [data-testid="stVerticalBlock"] > *:nth-child(n+3) {animation-delay: .08s;}
[data-testid="stMainBlockContainer"] > div > [data-testid="stVerticalBlock"] > *:nth-child(n+5) {animation-delay: .16s;}
[data-testid="stMainBlockContainer"] [data-testid="stColumn"] {animation: muncul .5s cubic-bezier(.2,.7,.2,1) backwards;}
[data-testid="stMainBlockContainer"] [data-testid="stColumn"]:nth-child(2) {animation-delay: .1s;}
[data-testid="stMainBlockContainer"] [data-testid="stColumn"]:nth-child(3) {animation-delay: .18s;}
[data-testid="stMainBlockContainer"] [data-testid="stColumn"]:nth-child(n+4) {animation-delay: .26s;}

[data-testid="stMainBlockContainer"] {transition: opacity .22s ease, transform .22s ease;}
[data-testid="stMain"] [data-testid="stMainBlockContainer"] {padding-top: .7vw !important;}   /* jarak atas halaman lebih rapat, berlaku di semua page */
.keluar [data-testid="stMainBlockContainer"] {opacity: 0; transform: translateY(-10px);}

KARTU {transition: transform .25s ease, box-shadow .25s ease;}
KARTU:hover {transform: translateY(-4px); box-shadow: 0 10px 24px rgba(10,110,128,.12);}

[data-stale="true"] {opacity: 1 !important; transition: none !important;}
[data-testid="stStatusWidget"] {visibility: hidden;}
@media (prefers-reduced-motion: reduce) {
  [data-testid="stMainBlockContainer"], [data-testid="stMainBlockContainer"] * {animation: none !important; transition: none !important;}
}
</style>
<script>
(function () {
  if (window.__transisi) return;          // pasang sekali saja, walau Streamlit menjalankan ulang skrip
  window.__transisi = true;
  document.addEventListener("click", function (e) {
    const a = e.target.closest('a[data-testid="stPageLink-NavLink"], [data-testid="stSidebarNav"] a');
    if (!a || a.__lanjut || a.getAttribute("aria-current") === "page") return;
    e.preventDefault(); e.stopPropagation();
    const asal = location.pathname;
    document.body.classList.add("keluar");                 // isi halaman memudar
    setTimeout(function () { a.__lanjut = true; a.click(); a.__lanjut = false; }, 220);
    const t0 = Date.now();
    const cek = setInterval(function () {                  // tampilkan lagi setelah halaman berganti
      if (location.pathname !== asal || Date.now() - t0 > 2500) {
        clearInterval(cek);
        setTimeout(function () { document.body.classList.remove("keluar"); }, 60);
      }
    }, 30);
  }, true);
})();
</script>""".replace("KARTU:hover", ", ".join(k + ":hover" for k in KARTU)).replace("KARTU", ", ".join(KARTU)), unsafe_allow_javascript=True)
pg.run()