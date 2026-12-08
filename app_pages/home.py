import os
import streamlit as st

from common import ANGGOTA, DOSEN, KELOMPOK, MATKUL, load, num

# ============ EDIT DI SINI ============
PARAGRAF = (
    "Untuk malam Natal, harga hotel di Bali bisa beda hingga tiga kali lipat, padahal yang mahal belum tentu lebih baik. "
    "Kami memberi {n} properti Value Score untuk menunjukkan mana yang paling worth it untuk harganya."
)

SPEK = [  # (label, isi) di bawah angka besar
    ("Sumber", "Booking.com"),
    ("Skenario", "1 kamar, 1 malam, 2 orang dewasa"),
    ("Tanggal menginap", "24–25 Des 2026"),
    ("Data diambil", "9 Sep 2026"),
]

JUDUL_TIM = "Meet the Team"   # foto: simpan di static/ dengan nama sesuai daftar ANGGOTA di common.py

KARTU = [
    ("1", "Bandingkan harga, rating, dan fasilitas antarwilayah",
     "app_pages/eksplorasi.py", "Market Overview"),
    ("2", "Temukan hotel yang paling worth it untuk harganya",
     "app_pages/detail.py", "Hotel Finder"),
    ("3", "Lihat temuan, metode, dan rekomendasi kami",
     "app_pages/behind.py", "Insights"),
]
# ======================================


def load_static_text(filename: str) -> str:
    with open(os.path.join("static", filename), encoding="utf-8") as f:
        return f.read()


h, _ = load()

st.html(f"<style>{load_static_text('home.css')}</style>")

# SLINGER
st.html("""
<img class="dekor-tinder" src="app/static/tinder.svg">
""")

# HEADER
kiri, kanan = st.columns([53, 37], gap="medium")

with kiri:
    st.html('<img class="logo1" src="app/static/logo1.svg">')
    st.html('<div class="sub">Hotel dengan Value Terbaik untuk Natal</div>')
    st.html(
        f'<p class="isi">{PARAGRAF.format(n=num(len(h)))}</p>'
    )

spek_html = "".join(f'<div class="k">{k}</div><div class="v">{v}</div>' for k, v in SPEK)

with kanan:
    st.html(f"""
    <div class="spek">
        <div class="jdl">Spesifikasi Data</div>

        <div class="baris">
            <div>
                <div class="ang">{num(len(h))}</div>
                <div class="lbl">properti</div>
            </div>

            <div>
                <div class="ang">{h.lokasi.nunique()}</div>
                <div class="lbl">wilayah</div>
            </div>
        </div>

        <div class="src">
            {spek_html}
        </div>

        <img class="pohon" src="app/static/pohon.svg">
    </div>
    """)

# KARTU NAVIGASI
for col, (no, q, p, label) in zip(
    st.columns(3, gap="medium"), KARTU
):
    with col.container(key=f"kartu{no}", height="stretch"):   # tinggi ketiga kartu selalu sama
        st.html(
            f'<div class="q">'
            f'<div class="no">{no}</div>'
            f'<div class="tx">{q}</div>'
            f'</div>'
        )
        st.page_link(p, label=f"{label} →")


# IDENTITAS KELOMPOK + PINTU KE HALAMAN ABOUT
def foto(nama, file):
    """Foto anggota kalau filenya sudah ada di static/ (.jpg, .jpeg, atau .png), kalau belum tampil inisial sebagai placeholder."""
    dasar = os.path.splitext(file)[0]
    for ext in (".jpg", ".jpeg", ".png", ".JPG", ".JPEG", ".PNG"):
        if os.path.exists(os.path.join("static", dasar + ext)):
            return f'<img src="app/static/{dasar + ext}" alt="{nama}">'
    return "".join(k[0] for k in nama.split()[:2]).upper()


with st.container(key="tim"):
    sub = " · ".join(x for x in (KELOMPOK, MATKUL, f"Dosen: {DOSEN}" if DOSEN else "") if x)
    kj, kb = st.columns([3, 1], vertical_alignment="center")
    kj.html(f'<div class="tim-jdl">{JUDUL_TIM}</div><div class="tim-sub">{sub}</div>')
    with kb.container(key="ke_about", horizontal=True, horizontal_alignment="right"):
        st.page_link("app_pages/about.py", label="About the Project", icon=":material/info:")
    st.html('<div class="tim">' + "".join(
        f'<div><div class="ft">{foto(nama, file)}</div><div class="nm">{nama}</div><div class="nim">{nim}</div></div>'
        for nama, nim, file in ANGGOTA) + "</div>")


# ==========================================
# EFEK SALJU HOMEPAGE (3 LAYER)
# ==========================================
st.html(
    f'<div id="snow-root"></div><script>{load_static_text("snow.js")}</script>',
    unsafe_allow_javascript=True,
)