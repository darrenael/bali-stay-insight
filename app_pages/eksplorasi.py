import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import pandas as pd
from common import MIN_N, SKALA_HARGA, SKALA_RATING, TEAL, MERAH, filtered, load, num, per_wilayah, peta, rp, warna

dec = lambda x, d=2: f"{x:.{d}f}".replace(".", ",")
rpj = rp
NAV = [("home", "app_pages/home.py", "Home"), ("eks", "app_pages/eksplorasi.py", "Market Overview"),
       ("det", "app_pages/detail.py", "Hotel Finder"), ("beh", "app_pages/behind.py", "Insights")]
S = st.session_state
FAS = {"Swimming Pool": "pool", "Private Pool": "private_pool", "Spa": "spa", "Gym": "gym", "Restoran": "restoran", "Bar": "bar"}

# semua ukuran dalam vw: ukuran Figma (frame 1920) / 1920 * 100
st.html("""<style>
.stApp {background: #FFEFE3 url("app/static/pasar.jpg") center / cover fixed no-repeat !important;}
[data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stHeader"] {background: transparent !important;}
.block-container, [data-testid="stMainBlockContainer"] {max-width: 100% !important; padding: 1.6vw 2.2vw 3vw 2.2vw !important;}

.judul {font-size: 2.44vw; font-weight: 700; color: #1b1b1b;}
[class*="st-key-nav_"] [data-testid="stElementContainer"], [class*="st-key-nav_"] [data-testid="stPageLink"], [class*="st-key-nav_"] a {width: 100% !important;}
[class*="st-key-nav_"] a {background: #fff; border-radius: .8vw; justify-content: center; padding: .9vw 0 !important;}
[class*="st-key-nav_"] a p {font-size: 1.04vw !important; font-weight: 500; color: #111;}
.st-key-nav_eks a {background: #0095AE;}
.st-key-nav_eks a p {color: #fff !important; font-weight: 700;}

@import url("https://fonts.googleapis.com/css2?family=Material+Symbols+Rounded:opsz,wght,FILL@24,500,1");
.kpis {display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr)); gap: .8rem;}   /* layar sempit: kartu turun ke baris baru */
.kpi {position: relative; background: rgba(255,255,255,.7); border: .12vw solid rgba(255,255,255,.9);
      border-radius: 1vw; padding: .7rem 3.6rem .7rem 1rem;}
.kl {font-size: clamp(11px, .9vw, 15px); font-weight: 600; color: #0A6E80; line-height: 1.2;}
.kv {font-size: clamp(18px, 1.75vw, 29px); font-weight: 800; color: #1b1b1b; line-height: 1.1; white-space: nowrap;margin: .3rem 0;}
.ks {font-size: clamp(10px, .83vw, 14px); color: #555;line-height: 1.2;}
.ik {position: absolute; top: .7rem; right: .7rem; font-family: "Material Symbols Rounded"; font-size: 22px; color: #0095AE;
     background: #DDF4F8; width: 2.4rem; height: 2.4rem; border-radius: 50%; display: flex; align-items: center; justify-content: center;}

[class*="st-key-card"] {background: rgba(255,255,255,.55); border: .12vw solid rgba(255,255,255,.9); border-radius: 1.2vw; padding: 1vw 1.2vw;}
.ct {font-size: clamp(14px, 1.2vw, 21px); font-weight: 700; color: #111;}
[class*="st-key-card"] [data-testid="stCaptionContainer"], [class*="st-key-card"] label p {font-size: clamp(12px, 1.04vw, 18px);}
[class*="st-key-card"] > [data-testid="stElementContainer"]:last-child {margin-top: auto;}   /* kalimat insight selalu di dasar kartu */
.st-key-card_peta > [data-testid="stElementContainer"]:has(iframe) {margin: auto 0;}   /* peta di tengah ruang antara judul dan insight */
.st-key-card_peta > [data-testid="stElementContainer"]:last-child {margin-top: 0;}
.ins {font-size: clamp(13px, 1.04vw, 18px); line-height: 1.45; color: #1b1b1b; background: rgba(255,255,255,.7); border-left: 4px solid #0095AE; border-radius: 6px; padding: .5vw .8vw; margin-top: .3vw;}
.ket {font-size: clamp(11px, .9vw, 15px); color: #444; margin-top: -.2vw;}

.st-key-cta, [data-testid="stLayoutWrapper"]:has(> .st-key-cta), [data-testid="stElementContainer"]:has(> .st-key-cta) {position: sticky; bottom: 1.2vw; z-index: 999;}
.st-key-cta {background: rgba(205,240,248,.88); backdrop-filter: blur(.8vw); -webkit-backdrop-filter: blur(.8vw); border: .15vw solid #7AE0EE; border-radius: 1.2vw; padding: .9vw 1.2vw;}
.st-key-cta [data-testid="stElementContainer"], .st-key-cta [data-testid="stPageLink"], .st-key-cta a {width: 100% !important;}
.cta-tx {font-size: 1.04vw; color: #111;}
.st-key-cta a {background: #0095AE; border-radius: .6vw; justify-content: center; padding: .8vw 0 !important;}
.st-key-cta a p {color: #fff !important; font-size: 1.04vw !important; font-weight: 700;}
.st-key-wt {gap: .4rem !important;}   /* "Warna titik:" menempel ke tombol Harga | Rating */
.st-key-fas_hapus button p {font-size: clamp(11px, .85vw, 14px); color: #0A6E80; font-weight: 600;}
[data-testid="stPlotlyChart"] .nsdrag, [data-testid="stPlotlyChart"] .ndrag, [data-testid="stPlotlyChart"] .sdrag {pointer-events: none !important;}   /* label faktor/wilayah tidak bisa ditarik naik-turun; zoom kotak tetap bisa */
</style>""")

v, total = filtered(), len(load()[0])
if v.empty:
    st.warning("Tidak ada hotel yang lolos filter. Longgarkan filter di sidebar.")
    st.stop()
w = per_wilayah(v)

# --- judul + navigasi
kt, kn = st.columns([38, 62], vertical_alignment="center")
kt.html('<div class="judul">Market Overview</div>')
for col, (k, p, lb) in zip(kn.columns(4, gap="small"), NAV):
    with col.container(key=f"nav_{k}"):
        st.page_link(p, label=lb)

# --- 5 KPI (seragam, dibedakan dengan ikon; satu grid supaya tingginya sama dan bisa turun baris di layar sempit)
sar = (v.termasuk_sarapan == "Ya")
KARTU_KPI = [
    ("hotel", "Total Hotel", num(len(v)), f"dari {num(total)} properti"),
    ("payments", "Median Harga/Malam", rpj(v.harga_rp.median()), f"rata-rata {rpj(v.harga_rp.mean())}"),
    ("star", "Rata-rata Rating", f"{dec(v.rating_skor.mean(), 1)} / 10", f"n = {num(v.rating_skor.notna().sum())} hotel"),
    ("beach_access", "Properti Beachfront", f"{v.beachfront.mean():.0%}", f"{num(v.beachfront.sum())} hotel"),
    ("free_breakfast", "Termasuk Sarapan", f"{sar.mean():.0%}", f"{num(sar.sum())} hotel"),
]
st.html('<div class="kpis">' + "".join(
    f'<div class="kpi"><div class="kl">{lb}</div><div class="kv">{val}</div><div class="ks">{sub}</div><div class="ik">{ik}</div></div>'
    for ik, lb, val, sub in KARTU_KPI) + "</div>")

# --- kalimat insight dinamis: hanya wilayah dengan >= MIN_N hotel supaya tidak dikuasai wilayah kecil
w15 = w[w.n >= MIN_N]
ins = lambda teks: st.html(f'<div class="ins">{teks}</div>')
SEDIKIT = "Data terlalu sedikit untuk dibandingkan antarwilayah. Longgarkan filter atau pilih lebih banyak wilayah."

# --- peta (titik per hotel) + histogram
v = v.assign(juta=v.harga_rp / 1e6)
a, b = st.columns([1.5, 1], gap="small")
with a.container(key="card_peta", height="stretch"):
    kj, kw = st.columns([3, 2], vertical_alignment="top")   # judul rata atas, sejajar dengan judul kartu distribusi di sebelahnya
    kj.html('<div class="ct">Peta Sebaran Hotel</div>')
    with kw.container(horizontal=True, horizontal_alignment="right", vertical_alignment="center", gap=None, key="wt"):
        st.html('<div class="ket" style="margin:0">Warna titik:</div>', width="content")
        ukur = st.segmented_control("Warna titik", ["Harga", "Rating"], default="Harga", label_visibility="collapsed")
    if ukur != "Rating":   # 5 kelas kuantil supaya beberapa vila mewah tidak membuat hotel lain sewarna semua
        batas = sorted(set(v.harga_rp.quantile([.2, .4, .6, .8]).round(-4)))
        kelas = pd.cut(v.harga_rp, [0, *batas, float("inf")], labels=False, include_lowest=True)
        tepi = [0, *batas, None]
        label = [f"< {rp(tepi[1])}" if i == 0 else (f"≥ {rp(tepi[i])}" if tepi[i + 1] is None else f"{rp(tepi[i])}–{rp(tepi[i + 1])}")
                 for i in range(len(tepi) - 1)]
        judul, stops = "Harga/malam", SKALA_HARGA
    else:
        batas = [7, 8, 8.5, 9]
        kelas = pd.cut(v.rating_skor, [0, *batas, 10.01], labels=False, right=False)
        label = ["< 7", "7–7,9", "8–8,4", "8,5–8,9", "≥ 9"]
        judul, stops = "Rating", SKALA_RATING
    k = len(label)
    cs = [warna(i / max(k - 1, 1), stops) for i in range(k)]
    titik = [{"lat": x.latitude, "lon": x.longitude, "r": 4, "c": "#B9B9B9" if pd.isna(c) else cs[int(c)],
              "tip": f"<b>{x.nama}</b><br>{x.lokasi}<br>{rp(x.harga_rp)} · " + ("belum ada rating" if pd.isna(x.rating_skor) else f"rating {dec(x.rating_skor, 1)}")}
             for x, c in zip(v.itertuples(), kelas) if pd.notna(x.latitude)]
    leg = list(zip(cs, label)) + ([("#B9B9B9", "Belum ada rating")] if ukur == "Rating" and v.rating_skor.isna().any() else [])
    st.iframe(peta(titik, pin=False, legenda={"judul": judul, "kelas": leg}), height=400)
    if len(w15) >= 2:
        mh, mr = w15.loc[w15.harga.idxmax()], w15.loc[w15.rating.idxmax()]
        ins(f"Harga tertinggi di <b>{mh.lokasi}</b> (median {rp(mh.harga)}); rating tertinggi di <b>{mr.lokasi}</b> ({dec(mr.rating, 1)}).")
    else:
        ins(SEDIKIT)
with b.container(key="card_hist", height="stretch"):
    st.html('<div class="ct">Distribusi Harga/Malam (Rp jt)</div>'
            f'<div class="ket"><span style="color:{MERAH}">━━</span> Median &nbsp;&nbsp; <span style="color:{MERAH}">╍╍</span> Rata-rata</div>')
    BATAS = 5   # juta; hotel di atasnya dikumpulkan di batang terakhir "≥ 5 jt", jadi tidak ada data yang hilang
    xb = v.juta.clip(upper=BATAS + .05)
    fig = go.Figure(go.Histogram(x=xb, xbins=dict(start=0, end=BATAS + .25, size=.25), marker_color=TEAL,
                                 hovertemplate="Rp%{x} jt<br>%{y} hotel<extra></extra>"))
    lebih = int((v.juta > BATAS).sum())
    if lebih:
        fig.add_annotation(x=BATAS + .12, y=lebih, yanchor="bottom", yshift=2, text=str(lebih), showarrow=False, font_size=11)
    med, rata = v.juta.median(), v.juta.mean()
    fig.add_vline(x=min(med, BATAS), line_color=MERAH)
    fig.add_vline(x=min(rata, BATAS), line_color=MERAH, line_dash="dash")
    fig.update_xaxes(title="Harga (juta Rp)", range=[0, BATAS + .3], tickvals=list(range(BATAS + 1)), ticktext=[*map(str, range(BATAS)), "≥ 5"])
    fig.update_yaxes(title="Jumlah hotel")
    fig.update_layout(margin=dict(l=0, r=0, t=24, b=0), height=340, bargap=.05, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, width="stretch")
    pct = (v.harga_rp < 1.5e6).mean()
    if rata > med * 1.1:
        ins(f"<b>{pct:.0%}</b> hotel bertarif di bawah Rp1,5 jt. Median ({rp(med * 1e6)}) lebih rendah dari rata-rata ({rp(rata * 1e6)}) "
            "karena ada hotel mewah di ujung kanan, jadi median lebih mewakili harga normal.")
    else:
        ins(f"<b>{pct:.0%}</b> hotel bertarif di bawah Rp1,5 jt. Median ({rp(med * 1e6)}) dan rata-rata ({rp(rata * 1e6)}) berdekatan, "
            "jadi sebaran harganya cukup merata.")

# --- rentang harga (dumbbell) + cari fasilitas
c, d = st.columns([1.5, 1], gap="small")
with c.container(key="card_kuartil", height="stretch"):
    satu = v.lokasi.nunique() == 1   # satu wilayah dipilih -> rinci per sub-area
    grp = "sub_area" if satu else "lokasi"
    g = v.assign(sub_area=v.sub_area.fillna("Lainnya"))
    if satu:   # sub-area dengan < 3 hotel digabung supaya baris tidak berisi 1-2 hotel saja
        kecil = g.sub_area.map(g.sub_area.value_counts()) < 3
        g.loc[kecil, "sub_area"] = "Lainnya"
    q = g.groupby(grp).juta.describe(percentiles=[.25, .5, .75])[["count", "25%", "50%", "75%"]].sort_values("50%")
    q.columns = ["n", "q1", "med", "q3"]
    nama = f"Sub-area di {v.lokasi.iloc[0]}" if satu else "Wilayah"
    st.html(f'<div class="ct">Rentang Harga per {"Sub-area" if satu else "Wilayah"} (Rp jt)</div>'
            '<div class="ket">Garis = rentang harga 50% hotel di tengah (25%–75%) · Titik = median · Pudar = kurang dari '
            f'{MIN_N} hotel</div>')
    lab = [f"{i} (n={int(r.n)})" for i, r in q.iterrows()]
    andal = q.n >= MIN_N
    fig = go.Figure()
    for ok, op in ((True, 1), (False, .35)):
        s = q[andal == ok]
        if s.empty:
            continue
        ys = [l for l, a_ in zip(lab, andal) if a_ == ok]
        fig.add_trace(go.Scatter(x=[x for a_, b_ in zip(s.q1, s.q3) for x in (a_, b_, None)], y=[y for y in ys for _ in range(3)],
                                 mode="lines", line=dict(color=TEAL, width=7), opacity=op, hoverinfo="skip", showlegend=False))
        fig.add_trace(go.Scatter(x=s.med, y=ys, mode="markers", marker=dict(color=MERAH, size=10, line=dict(color="#fff", width=1.5)), opacity=op,
                                 customdata=s[["q1", "q3", "n"]].values, showlegend=False,
                                 hovertemplate="<b>%{y}</b><br>Median Rp%{x:.2f} jt<br>25%–75%: Rp%{customdata[0]:.2f}–%{customdata[1]:.2f} jt<extra></extra>"))
    fig.update_yaxes(categoryorder="array", categoryarray=lab, title=None)
    fig.update_xaxes(title="Harga (juta Rp)", rangemode="tozero")
    TINGGI = max(300, 24 * len(q) + 70)   # dipakai juga untuk tinggi tabel fasilitas di sebelahnya
    fig.update_layout(margin=dict(l=0, r=0, t=10, b=0), height=TINGGI, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, width="stretch")
    qa = q[andal]
    if len(qa) >= 2:
        hi_, lo_ = qa.iloc[-1], qa.iloc[0]
        rng = lambda r: f"Rp{dec(r.q1)}–{dec(r.q3)} jt"
        ins(f"Rentang harga tertinggi di <b>{qa.index[-1]}</b> ({rng(hi_)}); paling terjangkau di <b>{qa.index[0]}</b> ({rng(lo_)}).")
    else:
        ins(SEDIKIT if not satu else f"Sub-area di {v.lokasi.iloc[0]} belum punya cukup hotel (minimal {MIN_N}) untuk dibandingkan.")
with d.container(key="card_fasilitas", height="stretch"):
    st.html('<div class="ct">Cari Hotel Berdasarkan Fasilitas</div>')
    u = v
    # pilihan fasilitas disimpan di S.fas_pilih, dipakai bersama tabel Daftar Rekomendasi Hotel di Hotel Finder
    S.setdefault("fas_pilih", [])
    S["eks_fas"] = [x for x in S.fas_pilih if x in FAS]
    with st.container(horizontal=True, vertical_alignment="center", gap="small", key="fas_bar"):
        pilih = st.pills("Wajib ada", list(FAS), selection_mode="multi", label_visibility="collapsed", key="eks_fas",
                         on_change=lambda: S.update(fas_pilih=list(S.eks_fas))) or []
        if pilih:
            st.button("Hapus pilihan", icon=":material/close:", key="fas_hapus", type="tertiary",
                      on_click=lambda: S.update(fas_pilih=[]))
    for p in pilih:
        u = u[u[FAS[p]] == 1]
    if u.empty:
        st.caption("Tidak ada hotel dengan kombinasi fasilitas ini.")
    else:
        t = u.sort_values(["rating_skor", "jumlah_ulasan"], ascending=False)   # semua hotel; rating sama -> ulasan terbanyak di atas
        st.dataframe(t.assign(Harga=t.harga_rp.map(rp)).rename(columns={"nama": "Nama", "lokasi": "Wilayah", "rating_skor": "Rating"})
                     [["Nama", "Wilayah", "Harga", "Rating"]], hide_index=True, width="stretch", height=min(35 * len(t) + 38, TINGGI - 40),   # bisa di-scroll kalau barisnya banyak
                     column_config={"Nama": st.column_config.TextColumn(width="medium"), "Wilayah": st.column_config.TextColumn(width="small"),
                                    "Harga": st.column_config.TextColumn(width="small"),
                                    "Rating": st.column_config.NumberColumn(width="small", format="%.1f")})
        apa = "punya semua fasilitas yang dipilih" if pilih else "sesuai filter"
        ins(f"<b>{num(len(u))}</b> hotel {apa}, diurutkan dari rating tertinggi" + (" (scroll untuk melihat semua)." if len(u) > 15 else "."))

# --- bar bawah yang melayang (fixed) saat scroll
with st.container(key="cta"):
    x, y = st.columns([3, 2], vertical_alignment="center")
    x.html(f'<div class="cta-tx"><b>{num(len(v))} hotel</b> sesuai filter saat ini dengan rata-rata rating {dec(v.rating_skor.mean(), 1)}</div>')
    y.page_link("app_pages/detail.py", label="Lihat Hotel Finder →")
