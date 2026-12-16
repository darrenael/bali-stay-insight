import pandas as pd
import streamlit as st
from common import filtered, load, num, peta
from common import rp as rpj   # Rp580rb / Rp1,25jt

dec = lambda x, d=2: f"{x:.{d}f}".replace(".", ",")
jt = lambda x: f"{x / 1e3:.0f} rb" if x < 1e6 else f"{x / 1e6:.1f} jt".replace(".", ",")   # 580 rb / 1,2 jt (tabel)
ya = lambda x: x in ("Ya", 1, True)
NAV = [("home", "app_pages/home.py", "Home"), ("eks", "app_pages/eksplorasi.py", "Market Overview"),
       ("det", "app_pages/detail.py", "Hotel Finder"), ("beh", "app_pages/behind.py", "Insights")]
FAS = {"Swimming Pool": "pool", "Private Pool": "private_pool", "Spa": "spa", "Gym": "gym", "Restoran": "restoran", "Bar": "bar"}
KRITERIA = {"Termasuk sarapan": "termasuk_sarapan", "Pembatalan gratis": "pembatalan_gratis", "Beachfront": "beachfront"}
NAMA_SKOR = "Value Score"     # nama skor 0-100
LENCANA = "Santa's Pick"       # label untuk hotel dengan skor >= 70
HU = '<a href="https://doi.org/10.1080/13683500.2020.1810211" target="_blank">Hu &amp; Yang, 2021</a>'
SM = '<a href="https://doi.org/10.1007/s00355-018-1132-6" target="_blank">Seth &amp; McGillivray, 2018</a>'
S = st.session_state
S.setdefault("det_id", None)   # hotel yang detailnya tampil; None = yang teratas di tabel
S.setdefault("tbl_ver", 0)     # dinaikkan untuk mengosongkan pilihan tabel


@st.cache_data
def load_pred():   # dibuat oleh prep_data.py: harga wajar, peluang rating tinggi, dan skor tiap hotel
    return pd.read_csv("data/prediksi.csv").set_index("id_hotel")


def pilih(i):  # klik hotel serupa -> tampilkan detailnya, dan kosongkan pilihan tabel
    S.det_id, S.tbl_ver = i, S.tbl_ver + 1


def label_skor(x): return f"🎁 {LENCANA}" if x >= 70 else "Worth a Look" if x >= 50 else "Think Twice"
def label_rating(x): return "Luar biasa" if x >= 9 else "Sangat baik" if x >= 8 else "Baik" if x >= 7 else "Cukup"
def kelas_skor(x): return "" if pd.isna(x) else "g" if x >= 70 else "y" if x >= 50 else "r"
def warna_skor(x): return {"g": "background-color: #D5EEDD", "y": "background-color: #FFF0C8", "r": "background-color: #F9D5CF"}.get(kelas_skor(x), "")
def kpi(ik, lb, val, sub, k=""): return (f'<div class="kpi {k}"><div class="kh"><div class="kl">{lb}</div><div class="ik">{ik}</div></div>'
                                        f'<div class="kv">{val}</div><div class="ks">{sub}</div></div>')
def baris(lb, ok): return f'<div class="rw"><span>{lb}</span><span class="bd {"ya" if ok else "td"}">{"Ya" if ok else "Tidak"}</span></div>'


# warna & gaya selaras dengan Home dan Market Overview
st.html("""<style>
.st-key-nav_det a {background: #0095AE !important; box-shadow: 0 6px 16px rgba(0,149,174,.22);}
.st-key-nav_det a:hover {background: #0095AE !important; transform: none;}
.st-key-nav_det a p {color: #fff !important; font-weight: 700;}

.st-key-card_daftar [data-testid="stElementToolbar"] {display: none !important;}
.st-key-card_detail {padding: clamp(18px, 1.6vw, 28px) clamp(18px, 1.8vw, 32px) !important;}
.ct.fp {margin-bottom: .45vw;}
.tx.rumus {font-size: clamp(11px, .85vw, 14px); color: #444; margin-top: 0;}
.st-key-card_info [data-testid="stMarkdownContainer"] .katex {font-size: clamp(14px, 1.15vw, 20px);}
.st-key-card_info .katex-display {margin: 0 0 1.2rem !important;}

.nm {font-size: clamp(18px, 1.75vw, 30px); font-weight: 800; color: #111; line-height: 1.2;}
.tx {font-size: clamp(12px, .94vw, 16px); color: #1b1b1b; line-height: 1.55; margin: .4vw 0 .6vw;}
.tx ol {margin: .3vw 0 .5vw; padding-left: 1.3em;} .tx li {margin-bottom: .3vw;}
.tx a {color: #0A6E80; font-weight: 600; text-decoration: none; border-bottom: 1px dotted #0A6E80;}
.mut {font-size: clamp(12px, .94vw, 16px); color: #55666e; display: inline-flex; align-items: center; flex-wrap: wrap; gap: 8px; margin-top: 2px;}
.nm-badge {display: inline-block; font-size: clamp(11px, .82vw, 13px); font-weight: 700; color: #111; border-radius: 999px; padding: 2px 10px;}
.nm-badge.g {background: #D5EEDD; border: 1px solid #B6DBC4;}
.nm-badge.y {background: #FFF0C8; border: 1px solid #EFDDA3;}
.nm-badge.r {background: #F9D5CF; border: 1px solid #EDB7AD;}
.st-key-card_detail [data-testid="stExpander"] {background: rgba(255,255,255,.68); border: 1px solid rgba(0,149,174,.20); border-radius: 12px; overflow: hidden;}

.kgrid {display: grid; grid-template-columns: repeat(auto-fit, minmax(125px, 1fr)); gap: .6rem;}
.kgrid .kpi {padding: .75rem 1rem; box-shadow: 0 6px 18px rgba(0,0,0,.04);}
.kh {display: flex; justify-content: space-between; align-items: flex-start; gap: .4rem;}
.kpi.g {background: #D5EEDD; border-color: #B6DBC4;}
.kpi.y {background: #FFF0C8; border-color: #EFDDA3;}
.kpi.r {background: #F9D5CF; border-color: #EDB7AD;}
.kv small {font-size: clamp(11px, .94vw, 16px); font-weight: 600;}
.kgrid .ik {position: static; flex: none; font-size: 17px; width: 1.9rem; height: 1.9rem; margin: -.15rem -.15rem -.7rem 0;}

.rw {display: flex; justify-content: space-between; align-items: center; font-size: clamp(12px, .94vw, 16px); color: #111;
     padding: .48vw 0; border-bottom: 1px solid rgba(10,61,77,.09);}
.rw:last-child {border-bottom: none;}
.bd {color: #fff; font-weight: 700; font-size: clamp(11px, .85vw, 15px); border-radius: 999px; padding: .22vw 1.1vw;}
.bd.ya {background: #2E9E6B !important;}
.bd.td {background: #6B7B86 !important;}
.fchip {display: inline-block; background: #E4F6FA; border: 1px solid rgba(0,149,174,.22); color: #0A3D4D; font-weight: 600;
        font-size: clamp(11px, .9vw, 15px); border-radius: 999px; padding: .25vw .85vw; margin: 0 .4vw .4vw 0;}
.fchip.sm {background: rgba(255,255,255,.82); font-weight: 500; font-size: clamp(11px, .82vw, 13px); padding: .18vw .7vw; margin: 0 .35vw .35vw 0;}
.lg {display: inline-block; font-size: clamp(11px, .9vw, 15px); font-weight: 700; color: #111; border-radius: clamp(8px, .6vw, 12px);
     padding: .4vw .85vw; margin: 0 .45vw .4vw 0;}

.st-key-card_daftar [data-testid="stButtonGroup"] button {
    background: rgba(255,255,255,.75); border: 1px solid #0095AE; border-radius: 999px; min-height: 0; padding: 3px 11px;
    transition: background-color .18s ease, transform .18s ease;
}
.st-key-card_daftar [data-testid="stButtonGroup"] button:hover {background: #E6F8FC;}
.st-key-card_daftar [data-testid="stButtonGroup"] button p {font-size: clamp(11px, .88vw, 14px) !important; font-weight: 700; color: #0A3D4D;}
.st-key-card_daftar [data-testid="stButtonGroup"] button[aria-pressed="true"] {background: #0095AE; border-color: #0095AE;}
.st-key-card_daftar [data-testid="stButtonGroup"] button[aria-pressed="true"] p {color: #fff !important;}

.st-key-card_daftar [data-testid="stDownloadButton"] button {
    background: rgba(255,255,255,.82); border: 1px solid #0095AE; border-radius: 999px; color: #0A3D4D; font-weight: 700;
    transition: background-color .18s ease, transform .18s ease;
}
.st-key-card_daftar [data-testid="stDownloadButton"] button:hover {background: #E6F8FC; border-color: #0A6E80;}
.st-key-card_daftar [data-testid="stDownloadButton"] button:active {transform: scale(0.98) !important;}

.st-key-btnbook {display: flex; align-items: flex-end;}
.st-key-btnbook a {background: #0095AE; border: none; border-radius: clamp(8px, .6vw, 12px); padding: .65vw 1.5vw !important; min-height: 0 !important;
                   white-space: nowrap; gap: .5vw; width: max-content !important; min-width: max-content;
                   transition: background-color .35s ease, transform .65s cubic-bezier(0.16, 1, 0.3, 1), box-shadow .65s cubic-bezier(0.16, 1, 0.3, 1);}
.st-key-btnbook a:hover {background: #0A6E80 !important; transform: translateY(-2px); box-shadow: 0 6px 18px rgba(0,149,174,.24);}
.st-key-btnbook a:active {transform: scale(0.98) !important;}
.st-key-btnbook a p {color: #fff !important; font-size: clamp(12px, .94vw, 16px) !important; font-weight: 700; line-height: 1.2 !important;}
.st-key-btnbook a [data-testid="stIconMaterial"], .st-key-btnbook a span {color: #fff !important; font-size: clamp(14px, 1.1vw, 18px) !important; line-height: 1 !important;}

[class*="st-key-sim_"] button {justify-content: flex-start; background: rgba(255,255,255,.76); backdrop-filter: blur(8px);
                                border: .12vw solid rgba(255,255,255,.92); border-radius: clamp(10px, .9vw, 16px);
                                padding: .55vw .95vw; min-height: 0; box-shadow: 0 4px 12px rgba(0,0,0,.04); transition: transform .65s cubic-bezier(0.16, 1, 0.3, 1), background-color .35s ease, border-color .35s ease, box-shadow .65s cubic-bezier(0.16, 1, 0.3, 1);}
[class*="st-key-sim_"] button div {justify-content: flex-start !important;}
[class*="st-key-sim_"] button p {font-size: clamp(12px, .94vw, 16px); text-align: left; color: #111;}
[class*="st-key-sim_"] button:hover {border-color: #3DD5EA; background: rgba(230,248,252,.90); transform: translateY(-2px); box-shadow: 0 6px 16px rgba(10,110,128,.09);}
[class*="st-key-sim_"] button:active {transform: scale(0.99) !important;}

.st-key-card_detail [data-testid="stElementContainer"]:has(.info) {margin-bottom: -.6rem;}
.info summary {list-style: none; cursor: pointer; display: inline-flex; align-items: center; gap: .4rem;}
.info summary::-webkit-details-marker {display: none;}
.info .ii {color: #0A6E80; font-size: .8em;}
.info[open] .ii {color: #fff; background: #0A6E80; border-radius: 50%; padding: 0 .25em;}
.info .mut {font-size: clamp(11px, .85vw, 14px); margin-top: .2rem;}
.st-key-cari {gap: .2rem !important; flex-wrap: nowrap !important;}
.st-key-cari [data-testid="stElementContainer"]:has(input) {flex: 1 1 auto;}
.st-key-det_q_hapus button {padding: 0 .3rem; min-height: 0;}
.st-key-det_q_hapus button span {color: #0A6E80;}

@media (max-width: 640px) {
    .kgrid {grid-template-columns: repeat(2, 1fr) !important;}
    .st-key-btnbook {width: 100%;}
    .st-key-btnbook a {width: 100% !important; justify-content: center; padding: 10px 14px !important;}
    .rw {padding: 8px 0;}
    .bd {padding: 3px 12px;}
}
</style>""")

# --- judul + navigasi (rasio kolom SAMA di semua halaman supaya ukuran tombol tidak berubah)
kt, kn = st.columns([38, 62], vertical_alignment="center")
kt.html('<div class="judul">Hotel Finder</div>')
for col, (k, p, lb) in zip(kn.columns(4, gap="small"), NAV):
    with col.container(key=f"nav_{k}"):
        st.page_link(p, label=lb)

h, f = load()
v = filtered()
if v.empty:
    def _reset_filter():
        S["_reset_filter"] = True

    st.html('<div class="empty-card"><div class="empty-ico">search_off</div>'
            '<div class="empty-ttl">Tidak ada hotel yang sesuai filter</div>'
            '<div class="empty-sub">Coba longgarkan filter di sidebar atau reset semua filter untuk melihat seluruh properti.</div></div>')
    with st.container(key="empty_reset"):
        st.button("Reset Semua Filter", icon=":material/restart_alt:", on_click=_reset_filter)
    st.stop()
pr = load_pred()
v = v.assign(skor=v.id_hotel.map(pr.skor), wajar=v.id_hotel.map(pr.prediksi)).sort_values(["skor", "rating_skor"], ascending=False, na_position="last")

kiri, kanan = st.columns([45, 55], gap="small")
with kiri:
    with st.container(key="card_info"):
        st.html(f'<div class="ct-row"><span class="ct-left"><span class="ct-ico">workspace_premium</span><span class="ct">Apa itu {NAMA_SKOR}?</span></span></div>'
                f'<div class="tx">Murah belum tentu bagus, bagus belum tentu terjangkau. Value Score (0–100) menimbang harga dan rating '
                f'sama besar, dua hal yang umumnya dipertimbangkan tamu saat memilih hotel ({HU}; {SM}).</div>')
        st.latex(r"\text{Skor} = 100 \times \left(0{,}5 \times P_{\text{harga}} + 0{,}5 \times P_{\text{rating}}\right)")
        st.html('<div class="tx rumus"><i>P</i><sub>harga</sub> = peringkat persentil seberapa murah harga hotel dibanding harga wajarnya (0–1)<br>'
                '<i>P</i><sub>rating</sub> = peluang hotel mendapat rating ≥ 8,5 (0–1)</div>'
                f'<span class="lg" style="background:#D5EEDD">≥ 70 🎁 {LENCANA}</span><span class="lg" style="background:#FFF0C8">50–69 Worth a Look</span>'
                '<span class="lg" style="background:#F9D5CF">&lt; 50 Think Twice</span>'
                '<div class="tx" style="font-size:.9em; color:#555; margin-top:.2vw;"><i>Catatan:</i> label merah tidak berarti hotel '
                'tersebut buruk, hanya harganya relatif kurang sepadan dibandingkan hotel lain dengan kualitas serupa.</div>')

    with st.container(key="card_daftar"):
        st.html('<div class="ct-row" style="margin-bottom:.35rem"><span class="ct-left"><span class="ct-ico">format_list_bulleted</span><span class="ct">Daftar Rekomendasi Hotel</span></span></div>')
        c1, c2 = st.columns([1, 1], vertical_alignment="center")
        with c1.container(horizontal=True, vertical_alignment="center", gap=None, key="cari"):
            q = st.text_input("Cari hotel", placeholder="Cari nama hotel…", icon=":material/search:", label_visibility="collapsed", key="det_q")
            if q:   # tombol × untuk mengosongkan pencarian
                st.button("", icon=":material/close:", key="det_q_hapus", type="tertiary", help="Hapus pencarian",
                          on_click=lambda: S.update(det_q=""))
        # fasilitas ikut pilihan di Market Overview (S.fas_pilih); kriteria (sarapan, pembatalan, beachfront) disimpan di S.krit_pilih
        S.setdefault("fas_pilih", [])
        S.setdefault("krit_pilih", [])
        S["det_saring"] = [x for x in S.krit_pilih if x in KRITERIA] + [x for x in S.fas_pilih if x in FAS]

        def simpan_saring():
            S.krit_pilih = [x for x in S.det_saring if x in KRITERIA]
            S.fas_pilih = [x for x in S.det_saring if x in FAS]

        pilihan = st.pills("Saring", [*KRITERIA, *FAS], selection_mode="multi", label_visibility="collapsed", key="det_saring",
                           on_change=simpan_saring) or []
        fl = [x for x in pilihan if x in KRITERIA]
        ff = [x for x in pilihan if x in FAS]
        vs = v[v.nama.str.contains(q, case=False, regex=False, na=False)] if q else v
        for lb in fl:
            vs = vs[vs[KRITERIA[lb]].map(ya)]
        for lb in ff:
            vs = vs[vs[FAS[lb]] == 1]


        mode = c2.segmented_control("Tampilkan", ["5 teratas", f"Semua ({num(len(vs))})"], default="5 teratas", label_visibility="collapsed")
        semua = (mode or "").startswith("Semua")

        sig = (tuple(S.f_lokasi), S.f_harga, S.f_rating, S.f_ulasan, q, tuple(fl), tuple(ff))
        if S.get("det_sig") != sig:   # filter/pencarian berubah -> kembali ke hotel teratas
            S.det_sig, S.det_id, S.tbl_ver = sig, None, S.tbl_ver + 1

        t = (vs if semua else vs.head(5)).set_index("id_hotel")
        tkey = f"tbl_{S.tbl_ver}_{'all' if semua else 'top'}"   # ganti mode -> pilihan tabel kosong, hotel terbuka tetap (S.det_id)
        pre = S.get(tkey)
        if pre is not None and pre.selection.cells and pre.selection.cells[0][0] < len(t):   # klik sel mana pun -> pilih hotel baris itu
            S.det_id = int(t.index[pre.selection.cells[0][0]])
        sid = S.det_id if S.det_id in set(v.id_hotel) else (vs.id_hotel.iloc[0] if len(vs) else v.id_hotel.iloc[0])

        if t.empty:
            st.caption("Tidak ada hotel dengan kriteria dan fasilitas itu.")
        else:
            tabel = pd.DataFrame({"Hotel": t.nama, "Wilayah": t.lokasi, "Harga": t.harga_rp, "Rating": t.rating_skor, NAMA_SKOR: t.skor})
            sty = (tabel.style.apply(lambda row: ["background-color: #CEEEF2"] * len(row) if row.name == sid else [""] * len(row), axis=1)
                   .map(warna_skor, subset=[NAMA_SKOR]).format({"Harga": jt, "Rating": lambda x: dec(x, 1), NAMA_SKOR: "{:.0f}"}, na_rep="–"))
            cc = {"Hotel": st.column_config.TextColumn(width=140), "Wilayah": st.column_config.TextColumn(width=65),
                  "Harga": st.column_config.NumberColumn(width=60), "Rating": st.column_config.NumberColumn(width=52),
                  NAMA_SKOR: st.column_config.NumberColumn(width=70)}
            st.dataframe(sty, hide_index=True, height=min(40 + 35 * len(t), 390), column_config=cc,
                         on_select="rerun", selection_mode="single-cell", key=tkey)
            b1, b2 = st.columns([3, 2], vertical_alignment="center")
            b1.caption(f"Menampilkan {len(t)} dari {num(len(vs))} hotel · klik baris untuk melihat detailnya")
            yt = lambda s: s.map(lambda x: "Ya" if ya(x) else "Tidak")   # CSV untuk orang umum: Ya/Tidak, bukan 1/0
            unduh = pd.DataFrame({"Nama Hotel": vs.nama, "Wilayah": vs.lokasi, "Harga per Malam (Rp)": vs.harga_rp.round(),
                                  "Rating": vs.rating_skor, "Jumlah Ulasan": vs.jumlah_ulasan, NAMA_SKOR: vs.skor,
                                  "Termasuk Sarapan": yt(vs.termasuk_sarapan), "Pembatalan Gratis": yt(vs.pembatalan_gratis),
                                  "Beachfront": yt(vs.beachfront), "Link Booking.com": vs.link_detail})
            b2.download_button(f"Unduh {num(len(vs))} hotel (CSV)", unduh.to_csv(index=False).encode("utf-8-sig"), "rekomendasi_hotel_bali.csv",
                               "text/csv", icon=":material/download:", on_click="ignore", width="stretch")

r = v[v.id_hotel == sid].iloc[0]

with kanan, st.container(key="card_detail"):
    a, b = st.columns([3, 2], vertical_alignment="center")
    tempat = " · ".join(x for x in (r.sub_area if pd.notna(r.sub_area) and r.sub_area != r.lokasi else None, r.lokasi, "Bali") if x)
    badge_html = f'<span class="nm-badge {kelas_skor(r.skor)}">{label_skor(r.skor)}</span>' if pd.notna(r.skor) else ""
    a.html(f'<div class="nm">{r.nama}</div><div class="mut"><span>{tempat}</span>{badge_html}</div>')
    with b.container(key="btnbook"):
        st.link_button("Buka di Booking.com", r.link_detail, icon=":material/open_in_new:", width="content")

    if pd.notna(r.wajar):
        sel = r.harga_rp / r.wajar - 1
        ket_harga = f"{abs(sel):.0%} di {'bawah' if sel < 0 else 'atas'} harga wajar {rpj(r.wajar)}"
    else:
        ket_harga = "harga wajar belum bisa dihitung (belum ada rating)"
    skor = f'{r.skor:.0f}<small> / 100</small>' if pd.notna(r.skor) else "–"
    rating = dec(r.rating_skor, 1) if pd.notna(r.rating_skor) else "–"
    ket_rating = f"{label_rating(r.rating_skor)} · {num(r.jumlah_ulasan)} ulasan" if pd.notna(r.rating_skor) else "belum ada ulasan"
    st.html('<div class="kgrid">'
            + kpi("payments", "Harga per malam", rpj(r.harga_rp), ket_harga)
            + kpi("redeem", NAMA_SKOR, skor, label_skor(r.skor) if pd.notna(r.skor) else "tanpa rating", kelas_skor(r.skor))
            + kpi("star", "Rating", rating, ket_rating)
            + kpi("room_service", "Fasilitas", num(r.jumlah_fasilitas), "item fasilitas") + '</div>')

    m, i = st.columns([1.15, 1], gap="small", vertical_alignment="center")
    with m:  # peta Leaflet (ubin raster) lewat iframe: tanpa WebGL, ringan, jarum biru
        st.iframe(peta([{"lat": r.latitude, "lon": r.longitude}], zoom=15), height=230)
    i.html(baris("Termasuk sarapan", ya(r.termasuk_sarapan)) + baris("Pembatalan gratis", ya(r.pembatalan_gratis))
           + baris("Beachfront", ya(r.beachfront)))

    fh = f[f.id_hotel == r.id_hotel]
    populer = fh[fh.jenis_fasilitas == "Fasilitas populer"].fasilitas.tolist()   # fasilitas unggulan versi Booking.com untuk hotel ini
    semua_f = fh.fasilitas.tolist()
    top = (populer or semua_f)[:6]
    st.html('<div class="ct-row" style="margin-bottom:.45vw"><span class="ct-left"><span class="ct-ico">room_service</span><span class="ct">Fasilitas Populer</span></span></div>' + "".join(f'<span class="fchip">{x}</span>' for x in top)
            + (f'<span class="fchip">+{len(semua_f) - len(top)}</span>' if len(semua_f) > len(top) else ""))
    with st.expander(f"Semua fasilitas ({len(semua_f)})"):
        st.html("".join(f'<span class="fchip sm">{x}</span>' for x in semua_f))

    # hotel serupa: wilayah sama, rating setara/lebih tinggi, harga paling dekat (maksimal selisih ±30%)
    s = v[(v.lokasi == r.lokasi) & (v.id_hotel != r.id_hotel) & (v.rating_skor >= (r.rating_skor if pd.notna(r.rating_skor) else 0))
          & ((v.harga_rp / r.harga_rp - 1).abs() <= .3)]
    s = s.loc[(s.harga_rp - r.harga_rp).abs().sort_values().index].head(3)
    st.html('<details class="info"><summary class="ct-row"><span class="ct-left"><span class="ct-ico">compare_arrows</span><span class="ct">Hotel Serupa di Wilayah Ini</span></span> <span class="ii">ⓘ</span></summary>'
            '<div class="mut">Rating setara atau lebih tinggi, rentang harga yang sama (±30%)</div></details>')
    if s.empty:
        st.caption("Belum ada hotel serupa dengan harga yang sebanding.")
    for _, x in s.iterrows():
        d = round((x.harga_rp / r.harga_rp - 1) * 100)
        ptxt = f"{d:+d}%" if d else "0%"
        st.button(f"{x.nama}  ·  {rpj(x.harga_rp)}  ·  rating {dec(x.rating_skor, 1)}  ·  {ptxt} harga", key=f"sim_{int(x.id_hotel)}",
                  on_click=pilih, args=(int(x.id_hotel),), width="stretch")