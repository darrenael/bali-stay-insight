import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
import pandas as pd
from common import MIN_N, SKALA_HARGA, SKALA_RATING, TEAL, MERAH, filtered, load, num, per_wilayah, peta, rp, warna

dec = lambda x, d=2: f"{x:.{d}f}".replace(".", ",")
rpj = rp
GARIS_KONTRAS = "#0F3D4C"   # deep ocean navy: kontras tinggi terhadap cyan tanpa terkesan merah
SKALA_HARGA_MAP = ["#7AE0EE", "#22C1D6", "#008BA3", "#1E5F8A", "#1D3557"]
SKALA_RATING_MAP = ["#94D2BD", "#52B788", "#2A9D8F", "#0095AE", "#0A5C70"]
NAV = [("home", "app_pages/home.py", "Home"), ("eks", "app_pages/eksplorasi.py", "Market Overview"),
       ("det", "app_pages/detail.py", "Hotel Finder"), ("beh", "app_pages/behind.py", "Insights")]
S = st.session_state
FAS = {"Swimming Pool": "pool", "Private Pool": "private_pool", "Spa": "spa", "Gym": "gym", "Restoran": "restoran", "Bar": "bar"}

# semua ukuran dalam vw / clamp: ukuran Figma (frame 1920) / 1920 * 100
st.html("""<style>
.st-key-nav_eks a {background: #0095AE !important; box-shadow: 0 6px 16px rgba(0,149,174,.22);}
.st-key-nav_eks a:hover {background: #0095AE !important; transform: none;}
.st-key-nav_eks a p {color: #fff !important; font-weight: 700;}

[class*="st-key-card"] [data-testid="stCaptionContainer"], [class*="st-key-card"] label p {font-size: clamp(12px, 1.04vw, 18px);}
[class*="st-key-card"] > [data-testid="stElementContainer"]:last-child {margin-top: auto;}   /* kalimat insight selalu di dasar kartu */
.st-key-card_peta > [data-testid="stElementContainer"]:has(iframe) {margin: auto 0;}   /* peta di tengah ruang antara judul dan insight */
.st-key-card_peta > [data-testid="stElementContainer"]:last-child {margin-top: 0;}
.st-key-card_kuartil [data-testid="stVerticalBlock"],
.st-key-card_hist [data-testid="stVerticalBlock"] {gap: .25rem !important;}
.st-key-card_kuartil [data-testid="stPlotlyChart"] {margin-top: -6px !important;}
.ins {font-size: clamp(13px, 1.04vw, 18px); line-height: 1.45; color: #1b1b1b; background: rgba(255,255,255,.76);
      border-left: 4px solid #0095AE; border-radius: 8px; padding: clamp(8px, .5vw, 12px) clamp(10px, .8vw, 16px); margin-top: .3vw;}
.ket {font-size: clamp(11px, .9vw, 15px); color: #444; margin-top: -.2vw;}

.st-key-cta, [data-testid="stLayoutWrapper"]:has(> .st-key-cta), [data-testid="stElementContainer"]:has(> .st-key-cta) {position: sticky; bottom: 1.2vw; z-index: 999;}
.st-key-cta {background: rgba(205,240,248,.90); backdrop-filter: blur(.8vw); -webkit-backdrop-filter: blur(.8vw);
             border: .15vw solid #7AE0EE; border-radius: clamp(14px, 1.2vw, 22px); padding: clamp(12px, .9vw, 18px) clamp(16px, 1.2vw, 24px);
             box-shadow: 0 12px 32px rgba(10,110,128,.12);}
.st-key-cta [data-testid="stElementContainer"], .st-key-cta [data-testid="stPageLink"], .st-key-cta a {width: 100% !important;}
.cta-tx {font-size: clamp(13px, 1.04vw, 18px); color: #111;}
.st-key-cta a {background: #0095AE; border-radius: clamp(8px, .6vw, 12px); justify-content: center; padding: .8vw 0 !important;
               transition: background-color .35s ease, transform .65s cubic-bezier(0.16, 1, 0.3, 1), box-shadow .65s cubic-bezier(0.16, 1, 0.3, 1);}
.st-key-cta a:hover {background: #0A6E80 !important; transform: translateY(-2px); box-shadow: 0 8px 20px rgba(0,149,174,.25);}
.st-key-cta a:active {transform: scale(0.98) !important;}
.st-key-cta a p {color: #fff !important; font-size: clamp(13px, 1.04vw, 18px) !important; font-weight: 700;}

/* Bar ringkasan filter aktif */
.filter-bar {display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin: .2rem 0 .85rem;}
.fchip {display: inline-flex; align-items: center; gap: 5px; font-size: clamp(11px, .85vw, 14px); font-weight: 600;
        color: #0A3D4D; background: rgba(255,255,255,.72); backdrop-filter: blur(8px); -webkit-backdrop-filter: blur(8px);
        border: 1px solid rgba(255,255,255,.92); border-radius: 999px; padding: 4px 11px; box-shadow: 0 2px 8px rgba(0,0,0,.04);}
.fchip.aktif {background: rgba(221,244,248,.92); border-color: #7AE0EE; color: #0A6E80;}
.fchip .fi {font-family: "Material Symbols Rounded"; font-size: 15px; color: #0095AE;}

/* Pill fasilitas */
.st-key-card_fasilitas [data-testid="stButtonGroup"] button {
    background: rgba(255,255,255,.72); border: 1px solid #0095AE; border-radius: 999px; min-height: 0; padding: 3px 12px;
    transition: background-color .18s ease, transform .18s ease;
}
.st-key-card_fasilitas [data-testid="stButtonGroup"] button:hover {background: #E6F8FC;}
.st-key-card_fasilitas [data-testid="stButtonGroup"] button p {font-size: clamp(11px, .9vw, 15px) !important; font-weight: 700; color: #0A3D4D;}
.st-key-card_fasilitas [data-testid="stButtonGroup"] button[aria-pressed="true"] {background: #0095AE; border-color: #0095AE;}
.st-key-card_fasilitas [data-testid="stButtonGroup"] button[aria-pressed="true"] p {color: #fff !important;}

.st-key-wt {gap: .4rem !important;}
.st-key-fas_hapus button p {font-size: clamp(11px, .85vw, 14px); color: #0A6E80; font-weight: 600;}

@media (max-width: 640px) {
    .st-key-cta, [data-testid="stLayoutWrapper"]:has(> .st-key-cta), [data-testid="stElementContainer"]:has(> .st-key-cta) {
        position: static !important;
    }
    .st-key-cta a {padding: 10px 14px !important;}
    .fchip {padding: 3px 9px;}
}
</style>""")

# --- judul + navigasi
kt, kn = st.columns([38, 62], vertical_alignment="center")
kt.html('<div class="judul">Market Overview</div>')
for col, (k, p, lb) in zip(kn.columns(4, gap="small"), NAV):
    with col.container(key=f"nav_{k}"):
        st.page_link(p, label=lb)

h_all = load()[0]
v, total = filtered(), len(h_all)
if v.empty:
    def _reset_filter():
        S["_reset_filter"] = True

    st.html('<div class="empty-card"><div class="empty-ico">search_off</div>'
            '<div class="empty-ttl">Tidak ada hotel yang sesuai filter</div>'
            '<div class="empty-sub">Coba longgarkan filter di sidebar atau reset semua filter untuk melihat seluruh properti.</div></div>')
    with st.container(key="empty_reset"):
        st.button("Reset Semua Filter", icon=":material/restart_alt:", on_click=_reset_filter)
    st.stop()
w = per_wilayah(v)

# --- ringkasan filter aktif dari sidebar
wil_sel = S.get("wil_pilih", [])
wil_txt = "Semua Wilayah" if not wil_sel else (", ".join(wil_sel) if len(wil_sel) <= 2 else f"{len(wil_sel)} Wilayah")
chips = [("location_on", wil_txt, bool(wil_sel))]
if "f_harga" in S:
    lo_h, hi_h = S["f_harga"]
    harga_aktif = (lo_h * 1e6 > h_all.harga_rp.min()) or (hi_h * 1e6 < h_all.harga_rp.max())
    chips.append(("payments", f"{rpj(lo_h * 1e6)} – {rpj(hi_h * 1e6)}", harga_aktif))
if "f_rating" in S:
    min_rating_def = int(h_all.rating_skor.min())
    chips.append(("star", f"Rating ≥ {dec(S['f_rating'], 1)}", S["f_rating"] > min_rating_def))
if "f_ulasan" in S:
    chips.append(("reviews", f"Ulasan ≥ {num(S['f_ulasan'])}", S["f_ulasan"] > int(h_all.jumlah_ulasan.min())))
st.html('<div class="filter-bar">' + "".join(
    f'<span class="fchip{" aktif" if on else ""}"><span class="fi">{ico}</span>{txt}</span>'
    for ico, txt, on in chips
) + "</div>")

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
    kj.html('<div class="ct-row"><span class="ct-left"><span class="ct-ico">map</span><span class="ct">Peta Sebaran Hotel</span></span></div>')
    with kw.container(horizontal=True, horizontal_alignment="right", vertical_alignment="center", gap=None, key="wt"):
        st.html('<div class="ket" style="margin:0">Warna titik:</div>', width="content")
        ukur = st.segmented_control("Warna titik", ["Harga", "Rating"], default="Harga", label_visibility="collapsed")
    if ukur != "Rating":   # 5 kelas kuantil supaya beberapa vila mewah tidak membuat hotel lain sewarna semua
        batas = sorted(set(v.harga_rp.quantile([.2, .4, .6, .8]).round(-4)))
        kelas = pd.cut(v.harga_rp, [0, *batas, float("inf")], labels=False, include_lowest=True)
        tepi = [0, *batas, None]
        label = [f"< {rp(tepi[1])}" if i == 0 else (f"≥ {rp(tepi[i])}" if tepi[i + 1] is None else f"{rp(tepi[i])}–{rp(tepi[i + 1])}")
                 for i in range(len(tepi) - 1)]
        judul, stops = "Harga/malam", SKALA_HARGA_MAP
    else:
        batas = [7, 8, 8.5, 9]
        kelas = pd.cut(v.rating_skor, [0, *batas, 10.01], labels=False, right=False)
        label = ["< 7", "7–7,9", "8–8,4", "8,5–8,9", "≥ 9"]
        judul, stops = "Rating", SKALA_RATING_MAP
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
    st.html('<div class="ct-row"><span class="ct-left"><span class="ct-ico">bar_chart</span><span class="ct">Distribusi Harga/Malam (Rp jt)</span></span></div>'
            f'<div class="ket"><span style="color:{GARIS_KONTRAS}">━━</span> Median &nbsp;&nbsp; <span style="color:{GARIS_KONTRAS}">╍╍</span> Rata-rata</div>')
    BATAS = 5   # juta; hotel di atasnya dikumpulkan di batang terakhir "≥ 5 jt", jadi tidak ada data yang hilang
    xb = v.juta.clip(upper=BATAS + .05)
    edges = [round(i * .25, 2) for i in range(int((BATAS + .25) / .25) + 1)]
    counts = pd.cut(xb, bins=edges, right=False, include_lowest=True).value_counts().sort_index()
    centers = [round((iv.left + iv.right) / 2, 3) for iv in counts.index]
    labels = [f"≥ Rp{BATAS} jt" if iv.left >= BATAS else f"Rp{dec(iv.left)}–{dec(iv.right)} jt" for iv in counts.index]
    fig = go.Figure(go.Bar(
        x=centers,
        y=counts.values,
        width=.23,
        customdata=labels,
        marker=dict(
            color=counts.values,
            colorscale=[[0.0, "#C9F4FA"], [0.5, "#7AE0EE"], [1.0, "#1FC0D8"]],
            line=dict(width=0),
        ),
        hovertemplate="%{customdata}<br><b>%{y} hotel</b><extra></extra>",
    ))
    lebih = int((v.juta > BATAS).sum())
    if lebih:
        fig.add_annotation(x=BATAS + .12, y=lebih, yanchor="bottom", yshift=2, text=str(lebih), showarrow=False, font_size=11, font_color=GARIS_KONTRAS)
    med, rata = v.juta.median(), v.juta.mean()
    fig.add_vline(x=min(med, BATAS), line_color=GARIS_KONTRAS, line_width=2)
    fig.add_vline(x=min(rata, BATAS), line_color=GARIS_KONTRAS, line_width=2, line_dash="dash")
    fig.update_xaxes(title="Harga (juta Rp)", range=[0, BATAS + .3], tickvals=list(range(BATAS + 1)), ticktext=[*map(str, range(BATAS)), "≥ 5"],
                     showgrid=False, tickfont=dict(color="#334155", size=11))
    fig.update_yaxes(title="Jumlah hotel", gridcolor="rgba(15,61,76,.08)", zeroline=False, tickfont=dict(color="#334155", size=11))
    fig.update_layout(margin=dict(l=0, r=0, t=14, b=0), height=340, bargap=.06,
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      hoverlabel=dict(bgcolor="#fff", bordercolor="#1FC0D8", font=dict(color="#111")))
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
    st.html(f'<div class="ct-row"><span class="ct-left"><span class="ct-ico">tune</span><span class="ct">Rentang Harga per {"Sub-area" if satu else "Wilayah"} (Rp jt)</span></span></div>'
            '<div class="ket">Garis = rentang harga 50% hotel di tengah (25%–75%) · Titik = median · Pudar = kurang dari '
            f'{MIN_N} hotel</div>')
    lab = [f"{i} (n={int(r.n)})" for i, r in q.iterrows()]
    andal = q.n >= MIN_N
    fig = go.Figure()
    SKALA_BAR = ["#B8EFF8", "#7AE0EE", "#3DD5EA", "#1FC0D8"]
    n_row = max(len(q) - 1, 1)
    for idx_row, ((_, r), y_lab, is_ok) in enumerate(zip(q.iterrows(), lab, andal)):
        bar_col = warna(idx_row / n_row, SKALA_BAR)
        op = 1 if is_ok else .35
        fig.add_trace(go.Scatter(
            x=[r.q1, r.q3], y=[y_lab, y_lab], mode="lines",
            line=dict(color=bar_col, width=7), opacity=op, hoverinfo="skip", showlegend=False,
        ))
    for ok, op in ((True, 1), (False, .35)):
        s = q[andal == ok]
        if s.empty:
            continue
        ys = [l for l, a_ in zip(lab, andal) if a_ == ok]
        fig.add_trace(go.Scatter(x=s.med, y=ys, mode="markers", marker=dict(color=GARIS_KONTRAS, size=9, line=dict(color="#fff", width=1.5)), opacity=op,
                                 customdata=s[["q1", "q3", "n"]].values, showlegend=False,
                                 hovertemplate="<b>%{y}</b><br>Median Rp%{x:.2f} jt<br>25%–75%: Rp%{customdata[0]:.2f}–%{customdata[1]:.2f} jt<extra></extra>"))
    fig.update_yaxes(categoryorder="array", categoryarray=lab, title=None, tickfont=dict(color="#1E293B", size=11))
    fig.update_xaxes(title="Harga (juta Rp)", rangemode="tozero", gridcolor="rgba(15,61,76,.08)", zeroline=False, tickfont=dict(color="#334155", size=11))
    TINGGI = max(300, 24 * len(q) + 54)   # dipakai juga untuk tinggi tabel fasilitas di sebelahnya
    fig.update_layout(margin=dict(l=0, r=0, t=2, b=0), height=TINGGI,
                      plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                      hoverlabel=dict(bgcolor="#fff", bordercolor="#1FC0D8", font=dict(color="#111")))
    st.plotly_chart(fig, width="stretch")
    qa = q[andal]
    if len(qa) >= 2:
        hi_, lo_ = qa.iloc[-1], qa.iloc[0]
        rng = lambda r: f"Rp{dec(r.q1)}–{dec(r.q3)} jt"
        ins(f"Rentang harga tertinggi di <b>{qa.index[-1]}</b> ({rng(hi_)}); paling terjangkau di <b>{qa.index[0]}</b> ({rng(lo_)}).")
    else:
        ins(SEDIKIT if not satu else f"Sub-area di {v.lokasi.iloc[0]} belum punya cukup hotel (minimal {MIN_N}) untuk dibandingkan.")
with d.container(key="card_fasilitas", height="stretch"):
    # pilihan fasilitas disimpan di S.fas_pilih, dipakai bersama tabel Daftar Rekomendasi Hotel di Hotel Finder
    S.setdefault("fas_pilih", [])
    S["eks_fas"] = [x for x in S.fas_pilih if x in FAS]
    u = v
    for p in S["eks_fas"]:
        u = u[u[FAS[p]] == 1]
    st.html(f'<div class="ct-row"><span class="ct-left"><span class="ct-ico">pool</span><span class="ct">Cari Hotel Berdasarkan Fasilitas</span></span><span class="ct-badge">{num(len(u))} hotel</span></div>')
    with st.container(horizontal=True, vertical_alignment="center", gap="small", key="fas_bar"):
        pilih = st.pills("Wajib ada", list(FAS), selection_mode="multi", label_visibility="collapsed", key="eks_fas",
                         on_change=lambda: S.update(fas_pilih=list(S.eks_fas))) or []
        if pilih:
            st.button("Hapus pilihan", icon=":material/close:", key="fas_hapus", type="tertiary",
                      on_click=lambda: S.update(fas_pilih=[]))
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