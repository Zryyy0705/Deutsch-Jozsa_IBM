"""
09_luaran.py  --  Membuat tabel (Excel) dan gambar untuk laporan (Modul D, Bagian 6-8).

Input  : sim_ideal.json, data/sim_ideal_p1.json, data/raw/*.json,
         data/calibration/*.json, data/transpiled/*, log_eksekusi.csv
Output : hasil/hasil_analisis.xlsx
         figures/rangkaian/*.png   (diagram sebelum & sesudah transpilasi)
         figures/*.png             (grafik batang, A_bal vs n, P_benar vs CZ)

Tidak memakai kuota IBM (semua dari file lokal).
Konvensi bitstring: q0 di kiri (counts Qiskit dibalik).
"""
import os, json, glob
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from qiskit import qpy
from rangkaian import DAFTAR, dj_circuit

SHOTS = 4000
N_REP = 5
os.makedirs("hasil", exist_ok=True)
os.makedirs("figures/rangkaian", exist_ok=True)

# ------------------------------------------------------------------ data
def baca(p):
    with open(p) as f:
        return json.load(f)

def balik(counts):
    """Counts Qiskit (little-endian) -> probabilitas dengan q0 di kiri."""
    tot = sum(counts.values())
    return {k[::-1]: v / tot for k, v in counts.items()}

sim = {**baca("sim_ideal.json"), **baca("data/sim_ideal_p1.json")}
for k in sim:  # info jenis & n untuk rangkaian inti
    if k in DAFTAR:
        sim[k]["n"], sim[k]["jenis"] = DAFTAR[k][0], DAFTAR[k][1]

raw_inti = [baca(f"data/raw/rep{r}.json") for r in range(1, N_REP + 1)]
raw_p1 = [baca(f"data/raw/p1_rep{r}.json") for r in range(1, N_REP + 1)]
cal_inti = [baca(f"data/calibration/rep{r}_kalibrasi.json") for r in range(1, N_REP + 1)]
cal_p1 = [baca(f"data/calibration/p1_rep{r}_kalibrasi.json") for r in range(1, N_REP + 1)]

trans = pd.concat([pd.read_csv("data/transpiled/ringkasan_transpilasi.csv"),
                   pd.read_csv("data/transpiled/ringkasan_transpilasi_p1.csv")])
trans = trans.set_index("kode")

KODE_INTI = list(DAFTAR.keys())
KODE_P1 = list(raw_p1[0]["counts"].keys())
SEMUA = KODE_INTI + KODE_P1

# exp[kode] = list probabilitas per repetisi
exp = {k: [balik(r["counts"][k]) for r in raw_inti] for k in KODE_INTI}
exp.update({k: [balik(r["counts"][k]) for r in raw_p1] for k in KODE_P1})

# ------------------------------------------------------------------ besaran
def p_sukses(p, n, jenis):
    p0 = p.get("0" * n, 0.0)
    return p0 if jenis == "konstan" else 1 - p0

def tvd(p, q):
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(x, 0) - q.get(x, 0)) for x in keys)

def jawaban_ideal(kode):
    pr = sim[kode]["probs"]
    return max(pr, key=pr.get)

def kalibrasi_rangkaian(kode):
    cal = (cal_inti if kode in KODE_INTI else cal_p1)[0]["rangkaian"][kode]
    n = sim[kode]["n"]
    fisik = cal["qubit_fisik"]
    ukur = fisik[:n]                      # qubit input = virtual 0..n-1
    ro = [cal["qubit"][str(q)]["readout_error"] for q in ukur]
    t1 = [cal["qubit"][str(q)]["T1_us"] for q in fisik if cal["qubit"][str(q)]["T1_us"]]
    t2 = [cal["qubit"][str(q)]["T2_us"] for q in fisik if cal["qubit"][str(q)]["T2_us"]]
    cz = [e for e in cal["cz"].values() if e is not None]
    return {"qubit_fisik": fisik, "qubit_diukur": ukur,
            "readout_error_diukur": ro,
            "P_benar_prediksi_readout": float(np.prod([1 - e for e in ro])),
            "T1_rata_us": np.mean(t1) if t1 else np.nan,
            "T2_rata_us": np.mean(t2) if t2 else np.nan,
            "jumlah_pasangan_cz": len(cz),
            "galat_cz_rata": np.mean(cz) if cz else 0.0,
            "galat_cz_maks": max(cz) if cz else 0.0}

baris = []
for k in SEMUA:
    n, jenis = sim[k]["n"], sim[k]["jenis"]
    target = jawaban_ideal(k)
    ps = np.array([p_sukses(p, n, jenis) for p in exp[k]])
    pb = np.array([p.get(target, 0.0) for p in exp[k]])
    tv = np.array([tvd(p, sim[k]["probs"]) for p in exp[k]])
    m, sd = ps.mean(), ps.std(ddof=1)
    sig = np.sqrt(m * (1 - m) / SHOTS)
    kal = kalibrasi_rangkaian(k)
    baris.append({
        "kode": k, "kelompok": "P1" if k in KODE_P1 else ("P2" if k.startswith("P2") else "Inti"),
        "n": n, "jenis": jenis, "jawaban_ideal": target,
        "P_sukses_prediksi": 1.0,
        "P_sukses_simulasi": p_sukses(sim[k]["probs"], n, jenis),
        **{f"rep{i+1}": ps[i] for i in range(N_REP)},
        "P_sukses_rata": m, "P_sukses_SD": sd, "P_sukses_SE": sd / np.sqrt(N_REP),
        "sigma_shot": sig, "rasio_SD_sigma_shot": sd / sig if sig > 0 else np.nan,
        "P_benar_rata": pb.mean(), "P_benar_SD": pb.std(ddof=1),
        "P_benar_prediksi_readout": kal["P_benar_prediksi_readout"],
        "TVD_rata": tv.mean(), "TVD_SD": tv.std(ddof=1),
        "gerbang_2q": int(trans.loc[k, "gerbang_2q"]), "depth": int(trans.loc[k, "depth"]),
    })
ringkas = pd.DataFrame(baris)

# ------------------------------------------------------------------ A_bal
def a_bal_per_rep(kodes):
    out = []
    for i in range(N_REP):
        k_ = [p_sukses(exp[c][i], sim[c]["n"], "konstan") for c in kodes if sim[c]["jenis"] == "konstan"]
        s_ = [p_sukses(exp[c][i], sim[c]["n"], "seimbang") for c in kodes if sim[c]["jenis"] == "seimbang"]
        out.append(0.5 * (np.mean(k_) + np.mean(s_)))
    return np.array(out)

grup = {"n=1 (D1-D4)": ["D1", "D2", "D3", "D4"],
        "n=3 (J1-J4)": ["J1", "J2", "J3", "J4"],
        "n=3 tanpa ancilla (P2)": ["P2_J1", "P2_J3", "P2_J4"],
        "n=3 (J1,J3,J4; set oracle P1)": ["J1", "J3", "J4"]}
for n in sorted({sim[k]["n"] for k in KODE_P1}):
    grup[f"n={n} (P1)"] = [f"P1_n{n}_konstan", f"P1_n{n}_x0", f"P1_n{n}_paritas"]

abal_rows = []
for nama, kodes in grup.items():
    a = a_bal_per_rep(kodes)
    se = a.std(ddof=1) / np.sqrt(N_REP)
    abal_rows.append({"kelompok": nama, "n": sim[kodes[0]]["n"],
                      **{f"rep{i+1}": a[i] for i in range(N_REP)},
                      "A_bal_rata": a.mean(), "SD": a.std(ddof=1), "SE": se,
                      "A_bal_minus_0.5_per_SE": (a.mean() - 0.5) / se if se > 0 else np.inf})
abal = pd.DataFrame(abal_rows)

# ------------------------------------------------------------------ kalibrasi
kal_rows = []
for k in SEMUA:
    c = kalibrasi_rangkaian(k)
    kal_rows.append({"kode": k, "qubit_fisik": str(c["qubit_fisik"]),
                     "qubit_diukur": str(c["qubit_diukur"]),
                     "readout_error_diukur": str([round(e, 4) for e in c["readout_error_diukur"]]),
                     "P_benar_prediksi_readout": c["P_benar_prediksi_readout"],
                     "T1_rata_us": c["T1_rata_us"], "T2_rata_us": c["T2_rata_us"],
                     "jumlah_pasangan_cz": c["jumlah_pasangan_cz"],
                     "galat_cz_rata": c["galat_cz_rata"], "galat_cz_maks": c["galat_cz_maks"]})
kal_df = pd.DataFrame(kal_rows)
waktu_kal = sorted({c["kalibrasi_terakhir"] for c in cal_inti + cal_p1})

# ------------------------------------------------------------------ Excel
log = pd.read_csv("log_eksekusi.csv")
info = pd.DataFrame({"butir": [
    "Backend", "Shot per rangkaian", "Repetisi", "Konvensi bitstring",
    "P_sukses", "P_benar", "TVD", "sigma_shot", "A_bal",
    "P_benar_prediksi_readout", "Waktu kalibrasi backend yang tercatat"],
    "keterangan": [
    raw_inti[0]["backend"], SHOTS, N_REP, "q0 di kiri (counts Qiskit dibalik)",
    "konstan: P(0..0); seimbang: 1 - P(0..0)",
    "peluang bitstring jawaban ideal (mis. J4 -> 111)",
    "0.5 * sum |p_eksperimen - p_simulasi|",
    "sqrt(P(1-P)/N), N = shot",
    "0.5 * (rata P_sukses konstan + rata P_sukses seimbang), dihitung per repetisi",
    "prod(1 - galat readout qubit fisik yang diukur); prediksi bila hanya ada galat readout. "
    "Catatan: galat readout IBM adalah rata-rata galat baca |0> dan |1>; baca |0> biasanya lebih "
    "akurat, sehingga prediksi ini cenderung pesimis untuk hasil 0..0",
    "; ".join(waktu_kal)]})

with pd.ExcelWriter("hasil/hasil_analisis.xlsx", engine="openpyxl") as xw:
    info.to_excel(xw, sheet_name="Info", index=False)
    ringkas.round(5).to_excel(xw, sheet_name="Ringkasan", index=False)
    abal.round(5).to_excel(xw, sheet_name="A_bal", index=False)
    kal_df.round(5).to_excel(xw, sheet_name="Kalibrasi", index=False)
    trans.reset_index().to_excel(xw, sheet_name="Transpilasi", index=False)
    log.to_excel(xw, sheet_name="Log", index=False)
    for ws in xw.book.worksheets:
        for col in ws.columns:
            w = max(len(str(c.value)) if c.value is not None else 0 for c in col)
            ws.column_dimensions[col[0].column_letter].width = min(max(10, w + 2), 60)
        ws.freeze_panes = "B2"

# ------------------------------------------------------------------ gambar rangkaian
def p1_builder(kode):
    n = int(kode.split("_")[1][1:])
    nama = kode.split("_")[2]
    orc = {"konstan": lambda qc, n: None,
           "x0": lambda qc, n: qc.cx(0, n),
           "paritas": lambda qc, n: [qc.cx(i, n) for i in range(n)]}[nama]
    return dj_circuit(n, orc, measure=True, name=kode)

isa = {}
for path in ["data/transpiled/isa_circuits.qpy", "data/transpiled/isa_p1.qpy"]:
    with open(path, "rb") as f:
        for c in qpy.load(f):
            isa[c.name] = c

def simpan_rangkaian(kode):
    logis = DAFTAR[kode][2](True) if kode in DAFTAR else p1_builder(kode)
    fig = logis.draw("mpl")
    fig.suptitle(f"{kode} - sebelum transpilasi", fontsize=11)
    fig.savefig(f"figures/rangkaian/{kode}_logis.png", dpi=200, bbox_inches="tight")
    plt.close(fig)
    t = isa[kode]
    fig = t.draw("mpl", idle_wires=False, fold=40)
    fig.suptitle(f"{kode} - sesudah transpilasi (ibm_kingston), qubit fisik "
                 f"{t.layout.final_index_layout()}", fontsize=10)
    fig.savefig(f"figures/rangkaian/{kode}_transpilasi.png", dpi=200, bbox_inches="tight")
    plt.close(fig)

for k in SEMUA:
    simpan_rangkaian(k)

# ------------------------------------------------------------------ grafik batang
def label_batang(ax, bars, nilai, warna, ambang=0.005):
    """Tulis nilai probabilitas di atas batang (batang < ambang dilewati)."""
    for b, v in zip(bars, nilai):
        if v >= ambang:
            ax.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.3f}",
                    ha="center", va="bottom", fontsize=6.5, color=warna, rotation=90)
def batang(ax, kode):
    n = sim[kode]["n"]
    keys = [format(i, f"0{n}b") for i in range(2 ** n)]
    q = [sim[kode]["probs"].get(x, 0) for x in keys]
    arr = np.array([[p.get(x, 0) for x in keys] for p in exp[kode]])
    x = np.arange(len(keys)); w = 0.4
    b1 = ax.bar(x - w/2, q, w, label="Simulasi ideal", color="#4C72B0")
    b2 = ax.bar(x + w/2, arr.mean(0), w, yerr=arr.std(0, ddof=1), capsize=3,
                label="QPU (rata-rata ± SD)", color="#DD8452")
    label_batang(ax, b1, q, "#4C72B0")
    label_batang(ax, b2, arr.mean(0), "#B5562A")
    ax.set_xticks(x); ax.set_xticklabels(keys, rotation=45 if n > 1 else 0, fontsize=8)
    ax.set_title(f"{kode} ({sim[kode]['jenis']})", fontsize=10)
    ax.set_ylim(0, 1.15); ax.set_ylabel("Probabilitas")

# satu gambar per rangkaian inti + P2
for k in KODE_INTI:
    fig, ax = plt.subplots(figsize=(5, 3.4))
    batang(ax, k); ax.legend(fontsize=8)
    fig.tight_layout(); fig.savefig(f"figures/batang_{k}.png", dpi=200); plt.close(fig)

# gambar gabungan inti
fig, axs = plt.subplots(3, 4, figsize=(16, 11))
for ax, k in zip(axs.flat, KODE_INTI):
    batang(ax, k)
axs.flat[-1].axis("off")
h, l = axs.flat[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower right", bbox_to_anchor=(0.97, 0.12), fontsize=11)
fig.suptitle("Simulasi ideal vs QPU ibm_kingston (5 repetisi × 4000 shot); bitstring q0 di kiri")
fig.tight_layout(); fig.savefig("figures/batang_inti_gabungan.png", dpi=200); plt.close(fig)

# P1: terlalu banyak bitstring -> 3 kategori
fig, axs = plt.subplots(len(KODE_P1) // 3, 3, figsize=(13, 3 * len(KODE_P1) // 3))
for ax, k in zip(axs.flat, KODE_P1):
    n = sim[k]["n"]; tgt = jawaban_ideal(k); nol = "0" * n
    def kat(p):
        a = p.get(tgt, 0); b = p.get(nol, 0) if tgt != nol else 0
        return [a, b, 1 - a - b]
    q = kat(sim[k]["probs"]); arr = np.array([kat(p) for p in exp[k]])
    lab = [f"benar\n({tgt})", "0…0" if tgt != nol else "(=benar)", "lainnya"]
    x = np.arange(3); w = 0.4
    b1 = ax.bar(x - w/2, q, w, color="#4C72B0", label="Simulasi ideal")
    b2 = ax.bar(x + w/2, arr.mean(0), w, yerr=arr.std(0, ddof=1), capsize=3,
                color="#DD8452", label="QPU (rata-rata ± SD)")
    label_batang(ax, b1, q, "#4C72B0")
    label_batang(ax, b2, arr.mean(0), "#B5562A")
    ax.set_xticks(x); ax.set_xticklabels(lab, fontsize=8); ax.set_ylim(0, 1.2)
    ax.set_title(f"{k}  (CZ={int(trans.loc[k,'gerbang_2q'])})", fontsize=9)
axs.flat[0].legend(fontsize=8)
fig.suptitle("Pengayaan P1: simulasi ideal vs QPU (kategori hasil)")
fig.tight_layout(); fig.savefig("figures/batang_p1.png", dpi=200); plt.close(fig)

# ------------------------------------------------------------------ A_bal vs n
kurva = [("n=1 (D1-D4)", 1)] + [("n=3 (J1,J3,J4; set oracle P1)", 3)] + \
        [(f"n={n} (P1)", n) for n in sorted({sim[k]["n"] for k in KODE_P1})]
ab = abal.set_index("kelompok")
ns = [n for _, n in kurva]
fig, ax = plt.subplots(figsize=(6.5, 4))
ax.errorbar(ns, [ab.loc[g, "A_bal_rata"] for g, _ in kurva],
            yerr=[ab.loc[g, "SE"] for g, _ in kurva], fmt="o-", capsize=4, label="$A_{bal}$ QPU (± SE)")
ax.axhline(1, ls="--", c="g", lw=1, label="Ideal (1)")
ax.axhline(0.5, ls="--", c="r", lw=1, label="Acak / 1 query klasik (0,5)")
ax.set_xlabel("n (jumlah qubit input)"); ax.set_ylabel("$A_{bal}$"); ax.set_ylim(0.4, 1.05)
ax.set_title("Balanced accuracy terhadap n"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig("figures/abal_vs_n.png", dpi=200); plt.close(fig)

# P_benar per oracle vs n
r = ringkas.set_index("kode")
fig, ax = plt.subplots(figsize=(6.5, 4))
for nama, inti3 in [("konstan", "J1"), ("x0", "J3"), ("paritas", "J4")]:
    kodes = [inti3] + [f"P1_n{n}_{nama}" for n in ns[2:]]
    ax.errorbar(ns[1:], [r.loc[c, "P_benar_rata"] for c in kodes],
                yerr=[r.loc[c, "P_benar_SD"] for c in kodes], fmt="o-", capsize=3, label=nama)
ax.set_xlabel("n"); ax.set_ylabel("P(jawaban benar persis)")
ax.set_title("Peluang bitstring ideal terhadap n (± SD)"); ax.legend()
fig.tight_layout(); fig.savefig("figures/pbenar_vs_n.png", dpi=200); plt.close(fig)

# P_benar vs jumlah CZ
fig, ax = plt.subplots(figsize=(6.5, 4))
for kel, mk in [("Inti", "o"), ("P2", "s"), ("P1", "^")]:
    d = ringkas[ringkas.kelompok == kel]
    ax.errorbar(d.gerbang_2q, d.P_benar_rata, yerr=d.P_benar_SD, fmt=mk, capsize=3, label=kel)
ax.set_xlabel("Jumlah gerbang 2-qubit (CZ) setelah transpilasi")
ax.set_ylabel("P(jawaban benar persis)")
ax.set_title("Peluang bitstring ideal terhadap jumlah CZ"); ax.legend()
fig.tight_layout(); fig.savefig("figures/pbenar_vs_cz.png", dpi=200); plt.close(fig)

# P_benar terukur vs prediksi readout saja (pertanyaan diskusi 5)
fig, ax = plt.subplots(figsize=(5.5, 5))
ax.scatter(ringkas.P_benar_prediksi_readout, ringkas.P_benar_rata,
           c=ringkas.gerbang_2q, cmap="viridis")
lo = min(ringkas.P_benar_rata.min(), ringkas.P_benar_prediksi_readout.min()) - 0.02
ax.plot([lo, 1], [lo, 1], "k--", lw=1, label="y = x")
sc = ax.collections[0]; fig.colorbar(sc, ax=ax, label="Jumlah CZ")
ax.set_xlabel("Prediksi dari galat readout saja"); ax.set_ylabel("P(benar) terukur")
ax.set_title("Terukur vs prediksi readout"); ax.legend()
fig.tight_layout(); fig.savefig("figures/pbenar_vs_prediksi_readout.png", dpi=200); plt.close(fig)

# ------------------------------------------------------------------ ringkasan terminal
pd.set_option("display.width", 160)
print(abal[["kelompok", "A_bal_rata", "SE"]].round(4).to_string(index=False))
print("\nTersimpan: hasil/hasil_analisis.xlsx, figures/*.png, figures/rangkaian/*.png")
