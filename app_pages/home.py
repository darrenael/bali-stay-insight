import streamlit as st
import os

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

h, _ = load()

st.html("""<style>

/* BACKGROUND */
.stApp {
    background: #FFE3C5 url("app/static/homepage.png?v=3")
    top / 100% auto no-repeat fixed !important;
}

[data-testid="stAppViewContainer"],
[data-testid="stMain"],
[data-testid="stHeader"] {
    background: transparent !important;
}

[data-testid="stSidebar"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"] {
    display: none;
}

.block-container,
[data-testid="stMainBlockContainer"] {
    max-width: 100% !important;
    padding: 3vw 3.6vw 2rem 4vw !important;
}

[data-testid="stMainBlockContainer"] {
    position: relative !important;
}

/* HEADER */
.logo1 {
    display: block;
    width: 51vw;
    max-width: 100%;
    margin: .5vw 0 .3vw;
}

.sub {
    font-size: 2.87vw;
    font-weight: 600;
    line-height: 1.1;
    color: #fff;
    margin-top: 0;
    text-shadow: 0 .15vw .4vw rgba(0,0,0,.25);
}

.isi {
    font-size: clamp(14px, 1.25vw, 22px);
    font-weight: 600;
    line-height: 1.5;
    text-align: justify;
    color: #111;
    margin-top: 1vw;
}

/* SPESIFIKASI DATA */
.spek {
    background: #fff;
    border-radius: 2.1vw;
    padding: 1.6vw 2vw;
    margin-top: 1vw;
    position: relative;
    overflow: hidden;
}

.spek .jdl {
    font-size: 1.25vw;
    font-weight: 700;
    color: #111;
}

.spek .baris {
    display: flex;
    gap: 3.5vw;
    margin-top: .4vw;
}

.spek .ang {
    font-size: 3.87vw;
    font-weight: 700;
    color: #1FC0D8;
    line-height: 1.1;
}

.spek .lbl {
    font-size: clamp(13px, 1.25vw, 22px);
    font-weight: 700;
    color: #111;
}

.spek .src {
    display: grid;
    grid-template-columns: max-content 1fr;
    column-gap: 1.2vw;
    row-gap: .25vw;
    width: 70%;                 /* sisakan ruang untuk pohon natal di kanan */
    margin-top: 1.1vw;
    padding-top: .8vw;
    border-top: .1vw solid #CDEFF5;
    font-size: clamp(11px, .9vw, 16px);
    line-height: 1.35;
}

.spek .src .k {
    color: #1FC0D8;
    font-weight: 700;
}

.spek .src .v {
    color: #111;
    font-weight: 600;
}

/* POHON NATAL */
.pohon {
    position: absolute;
    right: 0;
    top: 0;
    height: 100%;
    width: auto;
    z-index: 3;
    pointer-events: none;
}

/* KARTU NAVIGASI */
[class*="st-key-kartu"] {
    background: rgba(255,255,255,.45);
    backdrop-filter: blur(1vw);
    -webkit-backdrop-filter: blur(1vw);
    border: .15vw solid rgba(255,255,255,.9);
    border-radius: 2.4vw;
    padding: 1.5vw 1.8vw;
    margin-top: 1.6vw;
}

.q {
    display: flex;
    flex-direction: column;     /* nomor di atas, teks di bawah */
    align-items: center;
    gap: .8vw;
    text-align: center;
}

.q .no {
    flex: none;
    width: 3.4vw;
    height: 3.4vw;
    border-radius: 50%;
    background: #3DD5EA;
    color: #fff;
    font-size: 1.74vw;
    font-weight: 700;
    display: flex;
    align-items: center;
    justify-content: center;
}

.q .tx {
    font-size: clamp(14px, 1.25vw, 22px);
    font-weight: 700;
    line-height: 1.3;
    color: #111;
    text-align: center;
}

[class*="st-key-kartu"] [data-testid="stElementContainer"],
[class*="st-key-kartu"] [data-testid="stPageLink"],
[class*="st-key-kartu"] a {
    width: 100% !important;
}

[class*="st-key-kartu"] > [data-testid="stElementContainer"]:last-child {margin-top: auto;}   /* tombol selalu di dasar kartu */
[class*="st-key-kartu"] > [data-testid="stElementContainer"]:first-child {flex: 1 1 auto; display: flex; flex-direction: column;}
[class*="st-key-kartu"] > [data-testid="stElementContainer"]:first-child > *,
[class*="st-key-kartu"] > [data-testid="stElementContainer"]:first-child [data-testid="stHtml"] {flex: 1 1 auto; display: flex; flex-direction: column;}
[class*="st-key-kartu"] .q {flex: 1 1 auto; gap: 0;}
[class*="st-key-kartu"] .q .no {margin-bottom: 1.3vw;}
[class*="st-key-kartu"] .q .tx {margin: auto 0;}
[class*="st-key-kartu"] {gap: 1.3vw !important;}   /* teks di tengah antara nomor dan tombol */

[class*="st-key-kartu"] a {
    background: #7AE0EE;
    border-radius: 999px;
    display: flex;
    justify-content: center;
    padding: .8vw 0 !important;
    min-height: 0 !important;
    margin-top: 0;
}

[class*="st-key-kartu"] a p {
    font-size: 1.62vw !important;
    line-height: 1.2 !important;
    font-weight: 700;
    color: #111;
    text-align: center;
}

/* SLINGER */
.dekor-tinder {
    display: block;
    position: absolute;
    top: -3.5vw;
    left: -4vw;
    width: calc(100% + 7.6vw);
    height: auto;
    z-index: 10;
    pointer-events: none;
}

/* KOTAK BAWAH */
.bawah-wrap {
    position: relative;
    width: 100%;
    display: flex;
    justify-content: space-between;
    align-items: stretch;
    margin-top: 1.6vw;
}

.bawah-kotak {
    width: 42%;
    min-height: 9.3vw;
    padding: 1.3vw 1.8vw;
    box-sizing: border-box;
    background: rgba(255,255,255,.45);
    backdrop-filter: blur(1vw);
    border: .15vw solid rgba(255,255,255,.9);
    border-radius: 2.4vw;
    -webkit-hyphens: auto;
    lang: id;
}

.bawah-kotak .jdl {
    font-size: clamp(16px, 1.45vw, 26px);
    font-weight: 800;
    color: #111;
    margin-bottom: .5vw;
}

.bawah-kotak ul {
    margin: 0;
    padding-left: 1.2em;
}

.bawah-kotak li {
    font-size: clamp(13px, 1.04vw, 19px);
    line-height: 1.45;
    color: #111;
    margin-bottom: .35vw;
    text-align: justify;
    hyphens: auto;              /* pemenggalan kata supaya tidak ada celah lebar */
}

.bawah-dekor {
    position: absolute;
    left: 42%;
    width: 16%;
    top: 0;
    height: 100%;
    object-fit: fill;
    pointer-events: none;
    z-index: 5;
}

</style>""")

st.html("""<style>
.bawah-kotak p.kes {margin: 0 0 .5vw; font-size: clamp(13px, 1.04vw, 19px); line-height: 1.45; color: #111; text-align: justify; hyphens: auto;}
</style>""")

st.html("""<style>
.st-key-tim {position: relative; background: rgba(255,255,255,.45); backdrop-filter: blur(1vw); -webkit-backdrop-filter: blur(1vw);
             border: .15vw solid rgba(255,255,255,.9); border-radius: 2.4vw; padding: 2.2vw 2.4vw 1.8vw; margin-top: 3vw; overflow: visible;}
.st-key-tim::before {content: ""; position: absolute; left: 50%; top: -2.4vw; transform: translateX(-50%); width: 14vw; height: 5.1vw;
                     background: url("app/static/dekorbwh.svg") center / contain no-repeat; pointer-events: none; z-index: 5;}   /* pita di tengah atas kotak */
.tim-jdl {font-size: clamp(18px, 1.75vw, 30px); font-weight: 800; color: #111; line-height: 1.2;}
.tim-sub {font-size: clamp(12px, .94vw, 16px); color: #444; margin-top: .2vw;}
.tim {display: grid; grid-template-columns: repeat(6, 1fr); gap: 1.4vw; margin-top: 1.4vw; text-align: center;}
.tim .ft {width: 7.5vw; height: 7.5vw; min-width: 64px; min-height: 64px; margin: 0 auto .7vw; border-radius: 50%; border: .3vw solid #3DD5EA;
          background: #DDF4F8; overflow: hidden; display: flex; align-items: center; justify-content: center;
          color: #0A6E80; font-weight: 800; font-size: clamp(16px, 1.9vw, 34px);}
.tim .ft img {width: 100%; height: 100%; object-fit: cover;}
.tim .nm {font-size: clamp(12px, 1vw, 17px); font-weight: 800; color: #111; line-height: 1.25;}
.tim .nim {font-size: clamp(10px, .8vw, 13px); color: #0A6E80; font-weight: 700; margin-top: .25vw;}
.st-key-ke_about a {background: #7AE0EE; border-radius: 999px; padding: .55vw 1.6vw !important;}
.st-key-ke_about a:hover {background: #3DD5EA;}
.st-key-ke_about a p, .st-key-ke_about a span {color: #111 !important; font-weight: 700; font-size: clamp(13px, 1.1vw, 19px) !important;}
</style>""")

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
# EFEK SALJU HOMEPAGE
# ==========================================

st.html("""
<div id="snow-root"></div>

<script>
(() => {
    const root = document.getElementById("snow-root");
    if (!root) return;

    const oldCanvas = document.getElementById("homepage-snow");
    if (oldCanvas) oldCanvas.remove();

    const canvas = document.createElement("canvas");
    canvas.id = "homepage-snow";

    Object.assign(canvas.style, {
        position: "fixed",
        inset: "0",
        width: "100vw",
        height: "100vh",
        pointerEvents: "none",
        zIndex: "9999"
    });

    document.body.appendChild(canvas);

    const ctx = canvas.getContext("2d");

    const particles = [];
    const particleCount = 500;
    const groundStep = 2;

    let snowGround = [];
    let width = 0;
    let height = 0;
    let animationId = null;
    let started = false;
    let removed = false;

    // UKURAN CANVAS
    function resizeCanvas() {
        const ratio = Math.min(window.devicePixelRatio || 1, 1.5);

        width = window.innerWidth;
        height = window.innerHeight;

        canvas.width = width * ratio;
        canvas.height = height * ratio;

        ctx.setTransform(ratio, 0, 0, ratio, 0, 0);

        resizeGround();
    }

    // SESUAIKAN TUMPUKAN
    function resizeGround() {
        const newLength = Math.ceil(width / groundStep) + 1;

        if (snowGround.length === 0) {
            snowGround = new Array(newLength).fill(0);
            return;
        }

        snowGround.length = newLength;

        for (let i = 0; i < newLength; i++) {
            if (snowGround[i] === undefined) {
                snowGround[i] = 0;
            }
        }
    }

    // MEMBUAT BUTIR SALJU
    function createSnowflake() {
        return {
            x: Math.random() * width,
            y: -Math.random() * height,
            size: Math.random() * 2.5 + 1,
            speed: Math.random() * 1.5 + 0.5,
            drift: Math.random() * 0.6 - 0.3,
            opacity: Math.random() * 0.4 + 0.3
        };
    }

    // MENAMBAHKAN SALJU KE TUMPUKAN
    function addSnowToGround(x, size) {
        const i = Math.floor(x / groundStep);

        if (i < 0 || i >= snowGround.length) return;

        // BAGIAN TENGAH
        snowGround[i] += size * 1.4;

        // BAGIAN SAMPING
        for (let distance = 1; distance <= 3; distance++) {
            const amount = distance === 1
                ? size * 0.65
                : distance === 2
                    ? size * 0.3
                    : size * 0.1;

            if (i - distance >= 0) {
                snowGround[i - distance] += amount;
            }

            if (i + distance < snowGround.length) {
                snowGround[i + distance] += amount;
            }
        }
    }

    // INISIALISASI
    function initializeSnow() {
        resizeCanvas();

        for (let i = 0; i < particleCount; i++) {
            particles.push(createSnowflake());
        }
    }

    function smoothSnowGround() {
    const smoothed = [...snowGround];

    for (let i = 1; i < snowGround.length - 1; i++) {
        smoothed[i] =
            snowGround[i - 1] * 0.25 +
            snowGround[i] * 0.5 +
            snowGround[i + 1] * 0.25;
    }

    snowGround = smoothed;}

    // GAMBAR TUMPUKAN SALJU
    function drawSnowGround() {
    ctx.beginPath();
    ctx.moveTo(0, height);

    ctx.lineTo(0, height - snowGround[0]);

    for (let i = 0; i < snowGround.length - 1; i++) {
        const x1 = i * groundStep;
        const x2 = (i + 1) * groundStep;

        const y1 = height - snowGround[i];
        const y2 = height - snowGround[i + 1];

        ctx.quadraticCurveTo(
            x1 + groundStep / 2,
            y1,
            x2,
            (y1 + y2) / 2
        );
    }

    ctx.lineTo(width, height);
    ctx.closePath();

    ctx.fillStyle = "rgba(255, 255, 255, 0.95)";
    ctx.fill();
    }


    // ANIMASI UTAMA
    function animate() {
        if (removed || document.hidden) {
            animationId = null;
            return;
        }

        ctx.clearRect(0, 0, width, height);

        particles.forEach((snow, index) => {

            // GERAKKAN SALJU
            snow.y += snow.speed;
            snow.x += snow.drift;

            // BATAS KIRI DAN KANAN
            if (snow.x < -10) snow.x = width + 10;
            if (snow.x > width + 10) snow.x = -10;

            const i = Math.floor(snow.x / groundStep);

            // CEK PERMUKAAN SALJU
            let landed = false;

            if (i >= 0 && i < snowGround.length) {
                const surfaceY = height - snowGround[i];

                if (snow.y + snow.size >= surfaceY) {
                    addSnowToGround(snow.x, snow.size);
                    particles[index] = createSnowflake();
                    landed = true;
                }
            }

            // GAMBAR SALJU YANG MASIH JATUH
            if (!landed) {
                ctx.beginPath();
                ctx.arc(
                    snow.x,
                    snow.y,
                    snow.size,
                    0,
                    Math.PI * 2
                );

                ctx.fillStyle = `rgba(255,255,255,${snow.opacity})`;
                ctx.fill();
            }
        });
        // HALUSKAN PERMUKAAN TUMPUKAN
        smoothSnowGround();

        // GAMBAR TUMPUKAN
        drawSnowGround();

        animationId = requestAnimationFrame(animate);
    }

    // MULAI SALJU
    function startSnow() {
        if (removed || started) return;

        started = true;
        initializeSnow();
        animate();
    }

    // TAB TIDAK AKTIF
    function handleVisibility() {
        if (document.hidden) {
            if (animationId !== null) {
                cancelAnimationFrame(animationId);
                animationId = null;
            }
        } else if (started && animationId === null && !removed) {
            animate();
        }
    }

    // BERSIHKAN ANIMASI
    function cleanup() {
        if (removed) return;

        removed = true;
        clearTimeout(startTimer);

        if (animationId !== null) {
            cancelAnimationFrame(animationId);
        }

        window.removeEventListener("resize", resizeCanvas);
        document.removeEventListener(
            "visibilitychange",
            handleVisibility
        );

        canvas.remove();
    }

    window.addEventListener("resize", resizeCanvas);
    document.addEventListener(
        "visibilitychange",
        handleVisibility
    );

    // MULAI 2 DETIK SETELAH HOMEPAGE DIBUKA
    const startTimer = setTimeout(startSnow, 2000);

    // PANTAU PERGANTIAN HALAMAN
    const observer = new MutationObserver(() => {
        if (!root.isConnected) {
            cleanup();
            observer.disconnect();
        }
    });

    observer.observe(document.body, {
        childList: true,
        subtree: true
    });

})();
</script>
""", unsafe_allow_javascript=True)