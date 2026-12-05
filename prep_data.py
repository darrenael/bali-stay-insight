"""Dataset final (1 baris per hotel) -> data/hotel.csv, data/fasilitas.csv, data/prediksi.csv, data/model.json.
Jalankan sekali setiap dataset berubah:  python prep_data.py [hotel_bali_final_detail_25wilayah.csv]

Model dilatih ulang di sini dengan dataset final (butuh scikit-learn untuk perbandingan model):
  1. Regresi log(harga)            -> harga wajar tiap hotel
  2. Klasifikasi rating >= 8,5     -> peluang hotel mendapat rating tinggi
     Untuk keduanya dibandingkan beberapa model (validasi silang di data latih); model terbaik yang dipakai.
     Model linear (regresi linear / regresi logistik) selalu disimpan koefisiennya untuk interpretasi.
  3. Value Score = 50% (seberapa murah dibanding harga wajar, dalam persentil) + 50% (peluang rating tinggi)
"""
import json, os, sys
import numpy as np
import pandas as pd

SUMBER = sys.argv[1] if len(sys.argv) > 1 else "hotel_bali_final_detail_25wilayah.csv"
SEED, PORSI_UJI, BATAS_RATING, PEMBANDING = 42, .2, 8.5, "Kuta"
# angka proses pengumpulan & pembersihan data (dari proses scraping dan penggabungan tim), ditampilkan di halaman Di Balik Data
ALUR = {"detail": 1663, "listing": 2600, "tambahan": 26, "dihapus": 122}

raw = pd.read_csv(SUMBER)
raw = raw.rename(columns={"wilayah": "lokasi"})   # halaman lain memakai nama kolom `lokasi`; isinya 25 wilayah final

# ---------- fasilitas: teks "a | b | c" -> format long (1 baris per fasilitas)
def panjang(kolom, jenis):
    s = raw.set_index("id_hotel")[kolom].dropna().str.split("|").explode().str.replace(" ", " ").str.strip()
    return s[s != ""].rename("fasilitas").reset_index().assign(jenis_fasilitas=jenis)

fas = pd.concat([panjang("fasilitas_populer", "Fasilitas populer"), panjang("semua_fasilitas", "Semua fasilitas")])
fas = fas.drop_duplicates(["id_hotel", "fasilitas"])   # satu fasilitas cukup sekali per hotel (populer didahulukan)
low = fas.fasilitas.str.lower()

POLA = {"private_pool": "private pool", "pool": "swimming pool", "spa": r"\bspa\b",
        "gym": "fitness", "restoran": "restaurant", "bar": r"^bar(?: additional charge)?$"}
KOLOM = ["id_hotel", "nama", "lokasi", "sub_area", "latitude", "longitude", "alamat_lengkap", "harga_rp", "harga_asli_rp",
         "diskon", "rating_skor", "rating_kategori", "jumlah_ulasan", "jumlah_fasilitas", "beachfront", "termasuk_sarapan",
         "pembatalan_gratis", "link_detail"]
h = raw[KOLOM].copy()
for k, p in POLA.items():
    h[k] = h.id_hotel.isin(fas.id_hotel[low.str.contains(p)]).astype(int)
h["sub_area"] = h.sub_area.str.split(",").str[0].str.replace(r"\s*\(.*\)", "", regex=True).str.strip()   # "Pecatu, Uluwatu" -> "Pecatu"
h["is_villa"] = raw.detail_kamar_fasilitas.fillna("").str.lower().str.contains("villa|vila").astype(int).values

# ---------- data model: hanya hotel yang punya rating
m = h.dropna(subset=["rating_skor"]).reset_index(drop=True)
rng = np.random.default_rng(SEED)
uji = np.zeros(len(m), bool)
uji[rng.choice(len(m), int(round(len(m) * PORSI_UJI)), replace=False)] = True
wil = pd.get_dummies(m.lokasi, prefix="Wilayah", prefix_sep=": ").drop(columns=f"Wilayah: {PEMBANDING}").astype(float)
ya = lambda s: (s == "Ya").astype(float)


def matriks(kolom):
    return pd.concat([pd.DataFrame(kolom, index=m.index), wil], axis=1)


# ---------- 1. regresi linear log(harga)
XR = matriks({"Rating (+1 poin)": m.rating_skor, "Jumlah ulasan (log)": np.log1p(m.jumlah_ulasan), "Jumlah fasilitas (+1)": m.jumlah_fasilitas,
              "Beachfront": m.beachfront, "Sarapan": ya(m.termasuk_sarapan), "Diskon": ya(m.diskon), "Tipe villa": m.is_villa,
              "Private pool": m.private_pool, "Kolam renang": m.pool, "Fitness": m.gym, "Restoran": m.restoran})
yr = np.log(m.harga_rp.values)
A = np.column_stack([np.ones(len(m)), XR.values])
beta = np.linalg.lstsq(A[~uji], yr[~uji], rcond=None)[0]
pred_log = A @ beta
r2 = lambda y, f: 1 - ((y - f) ** 2).sum() / ((y - y.mean()) ** 2).sum()
reg = {"r2_latih": r2(yr[~uji], pred_log[~uji]), "r2_uji": r2(yr[uji], pred_log[uji]),
       "rmse_log": float(np.sqrt(((yr[uji] - pred_log[uji]) ** 2).mean())),
       "efek": {k: float(b) for k, b in zip(XR.columns, beta[1:])}}

# ---------- 2. regresi logistik rating >= 8,5 (fitur distandarkan supaya besar koefisien bisa dibandingkan)
XC = matriks({"Harga (log)": np.log(m.harga_rp), "Jumlah ulasan (log)": np.log1p(m.jumlah_ulasan), "Jumlah fasilitas": m.jumlah_fasilitas,
              "Beachfront": m.beachfront, "Sarapan": ya(m.termasuk_sarapan), "Pembatalan gratis": ya(m.pembatalan_gratis), "Diskon": ya(m.diskon),
              "Kolam renang": m.pool, "Private pool": m.private_pool, "Spa": m.spa, "Fitness": m.gym, "Restoran": m.restoran, "Bar": m.bar})
mu, sd = XC[~uji].mean(), XC[~uji].std().replace(0, 1)
Z = np.column_stack([np.ones(len(m)), ((XC - mu) / sd).values])
yc = (m.rating_skor >= BATAS_RATING).astype(float).values
w = np.zeros(Z.shape[1])
L2 = np.eye(len(w)) * 1.0
L2[0, 0] = 0   # intersep tidak dipenalti
for _ in range(100):   # IRLS (Newton) dengan penalti L2 kecil agar stabil untuk dummy wilayah yang kecil
    p = 1 / (1 + np.exp(-Z[~uji] @ w))
    g = Z[~uji].T @ (yc[~uji] - p) - L2 @ w
    H = (Z[~uji] * (p * (1 - p))[:, None]).T @ Z[~uji] + L2
    step = np.linalg.solve(H, g)
    w += step
    if np.abs(step).max() < 1e-8:
        break
prob = 1 / (1 + np.exp(-Z @ w))


def auc(y, s):   # luas di bawah kurva ROC (metode peringkat)
    r = pd.Series(s).rank().values
    n1 = y.sum()
    return float((r[y == 1].sum() - n1 * (n1 + 1) / 2) / (n1 * (len(y) - n1)))


tebak = prob[uji] >= .5
cm = {"TN": int(((~tebak) & (yc[uji] == 0)).sum()), "FP": int((tebak & (yc[uji] == 0)).sum()),
      "FN": int(((~tebak) & (yc[uji] == 1)).sum()), "TP": int((tebak & (yc[uji] == 1)).sum())}
kls = {"auc_uji": auc(yc[uji], prob[uji]), "auc_latih": auc(yc[~uji], prob[~uji]), "akurasi_uji": float((tebak == yc[uji]).mean()),
       "base_rate": float(yc.mean()), "cm": cm, "pengaruh": {k: float(b) for k, b in zip(XC.columns, w[1:])}}

# ---------- 3. perbandingan model + pilih yang terbaik
#   Skor validasi silang (5-fold x 3 ulangan) di data latih menentukan pilihan; data uji hanya untuk laporan akhir.
#   Kalau selisih skor dengan model terbaik < TOLERANSI, dipilih model yang lebih sederhana (urutan daftar = dari yang paling sederhana).
import warnings
from sklearn.ensemble import (HistGradientBoostingClassifier, HistGradientBoostingRegressor, RandomForestClassifier,
                              RandomForestRegressor)
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import accuracy_score, r2_score, roc_auc_score
from sklearn.model_selection import KFold, RepeatedKFold, RepeatedStratifiedKFold, StratifiedKFold, cross_val_predict, cross_val_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

warnings.filterwarnings("ignore")
TOLERANSI = .01
KANDIDAT_REG = {
    "Regresi linear": LinearRegression(),
    "Random Forest": RandomForestRegressor(500, min_samples_leaf=3, max_features=.5, random_state=SEED, n_jobs=-1),
    "Gradient Boosting": HistGradientBoostingRegressor(max_iter=300, learning_rate=.05, max_leaf_nodes=15, l2_regularization=1., random_state=SEED),
}
KANDIDAT_KLS = {
    "Regresi logistik": make_pipeline(StandardScaler(), LogisticRegression(C=1., max_iter=2000)),
    "Random Forest": RandomForestClassifier(500, min_samples_leaf=3, max_features="sqrt", random_state=SEED, n_jobs=-1),
    "Gradient Boosting": HistGradientBoostingClassifier(max_iter=300, learning_rate=.05, max_leaf_nodes=15, l2_regularization=1., random_state=SEED),
}


def pilih(hasil):
    terbaik = max(r["cv"] for r in hasil)
    return next(r["model"] for r in hasil if r["cv"] >= terbaik - TOLERANSI)


hasil_reg = []
for nama, mdl in KANDIDAT_REG.items():
    cv = cross_val_score(mdl, XR[~uji], yr[~uji], cv=RepeatedKFold(n_splits=5, n_repeats=3, random_state=SEED), scoring="r2")
    mdl.fit(XR[~uji], yr[~uji])
    hasil_reg.append({"model": nama, "cv": float(cv.mean()), "cv_sd": float(cv.std()),
                      "latih": float(r2_score(yr[~uji], mdl.predict(XR[~uji]))), "uji": float(r2_score(yr[uji], mdl.predict(XR[uji])))})
hasil_kls = []
for nama, mdl in KANDIDAT_KLS.items():
    cv = cross_val_score(mdl, XC[~uji], yc[~uji], cv=RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=SEED), scoring="roc_auc")
    mdl.fit(XC[~uji], yc[~uji])
    pu = mdl.predict_proba(XC[uji])[:, 1]
    hasil_kls.append({"model": nama, "cv": float(cv.mean()), "cv_sd": float(cv.std()), "uji": float(roc_auc_score(yc[uji], pu)),
                      "akurasi": float(accuracy_score(yc[uji], pu >= .5))})
pilih_reg, pilih_kls = pilih(hasil_reg), pilih(hasil_kls)

# model terpilih bukan model linear -> harga wajar / peluang diambil dari prediksi out-of-fold,
# supaya hotel di data latih tidak "dihafal" model (harga wajarnya tidak sama persis dengan harga aslinya)
if pilih_reg != "Regresi linear":
    pred_log = cross_val_predict(KANDIDAT_REG[pilih_reg], XR, yr, cv=KFold(5, shuffle=True, random_state=SEED))
if pilih_kls != "Regresi logistik":
    prob = cross_val_predict(KANDIDAT_KLS[pilih_kls], XC, yc, cv=StratifiedKFold(5, shuffle=True, random_state=SEED), method="predict_proba")[:, 1]
banding = {"regresi": hasil_reg, "klasifikasi": hasil_kls, "terpilih": {"regresi": pilih_reg, "klasifikasi": pilih_kls},
           "toleransi": TOLERANSI}

# ---------- 4. Value Score
selisih = pred_log - yr   # > 0: harga aktual lebih murah dari harga wajar
murah = pd.Series(selisih).rank(pct=True).values
skor = np.round(100 * (.5 * murah + .5 * prob))

os.makedirs("data", exist_ok=True)
h.drop(columns="is_villa").to_csv("data/hotel.csv", index=False)
fas.to_csv("data/fasilitas.csv", index=False)
pd.DataFrame({"id_hotel": m.id_hotel, "nama": m.nama, "lokasi": m.lokasi, "aktual": m.harga_rp, "prediksi": np.exp(pred_log).round(),
              "set": np.where(uji, "uji", "latih"), "peluang_rating_tinggi": prob.round(4), "skor": skor}).to_csv("data/prediksi.csv", index=False)

kosong = (raw.isna().mean() * 100).round(1)
info = {"n_hotel": len(raw), "n_kolom": raw.shape[1], "n_wilayah": int(h.lokasi.nunique()), "n_model": len(m),
        "n_latih": int((~uji).sum()), "n_uji": int(uji.sum()), "pembanding": PEMBANDING, "batas_rating": BATAS_RATING,
        "kosong": kosong[kosong > 0].sort_values(ascending=False).to_dict(), "alur": ALUR, "regresi": reg, "klasifikasi": kls,
        "banding": banding}
json.dump(info, open("data/model.json", "w"), indent=1, ensure_ascii=False)

print(f"{len(h)} hotel; {h.lokasi.nunique()} wilayah; model {len(m)} hotel (latih {(~uji).sum()}, uji {uji.sum()})")
print(f"Regresi: R2 latih {reg['r2_latih']:.3f}, R2 uji {reg['r2_uji']:.3f}, RMSE log {reg['rmse_log']:.3f}")
for jenis in ("regresi", "klasifikasi"):
    for r in banding[jenis]:
        print(f"  {jenis:11s} {r['model']:18s} CV {r['cv']:.3f} ± {r['cv_sd']:.3f}  uji {r['uji']:.3f}")
print("Model terpilih:", banding["terpilih"])
print(f"Klasifikasi: AUC uji {kls['auc_uji']:.3f}, akurasi uji {kls['akurasi_uji']:.3f}, base rate {kls['base_rate']:.3f}, CM {cm}")
