"""Fungsi bersama untuk semua script yang menyentuh IBM Quantum (04-08).

Sumber:
- Memuat kredensial tersimpan: https://quantum.cloud.ibm.com/docs/guides/initialize-account
- Memilih backend, target, dan properti kalibrasi:
  https://quantum.cloud.ibm.com/docs/guides/get-qpu-information
- Transpilasi dengan preset pass manager:
  https://quantum.cloud.ibm.com/docs/guides/transpile-with-pass-managers
  https://quantum.cloud.ibm.com/docs/api/qiskit/qiskit.transpiler.generate_preset_pass_manager
- Menyimpan rangkaian ke file: https://quantum.cloud.ibm.com/docs/api/qiskit/qpy
- Menjalankan Sampler dan membaca counts:
  https://quantum.cloud.ibm.com/docs/guides/get-started-with-sampler
  https://quantum.cloud.ibm.com/docs/guides/sampler-input-output
"""
import csv
import json
import os
import sys
from datetime import datetime

from qiskit import qpy
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler

BACKEND = "ibm_kingston"
SEED = 42            # transpilasi bisa diulang dengan hasil sama
SHOTS = 4000
LOG = "log_eksekusi.csv"


def backend():
    return QiskitRuntimeService().backend(BACKEND)


def transpilasi(circs, qpy_path, csv_path):
    """Transpilasi ke BACKEND, simpan rangkaian ISA (.qpy) dan ringkasannya (.csv)."""
    pm = generate_preset_pass_manager(backend=backend(), optimization_level=1,
                                      seed_transpiler=SEED)
    isa = pm.run(circs)

    rows = []
    print(f"{'Kode':18s} {'Depth':>5s} {'2q':>3s}  Qubit fisik (q0..qn)")
    for c in isa:
        n2q = sum(1 for ins in c.data if ins.operation.num_qubits == 2)
        fisik = c.layout.final_index_layout()
        rows.append({"kode": c.name, "depth": c.depth(), "gerbang_2q": n2q,
                     "qubit_fisik": fisik, "ops": json.dumps(dict(c.count_ops()))})
        print(f"{c.name:18s} {c.depth():5d} {n2q:3d}  {fisik}")

    os.makedirs(os.path.dirname(qpy_path), exist_ok=True)
    with open(qpy_path, "wb") as f:
        qpy.dump(isa, f)
    with open(csv_path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(f"\n{BACKEND}, optimization_level=1, seed={SEED}")
    print(f"Tersimpan: {qpy_path}, {csv_path}")


def kalibrasi(be, isa):
    """Galat readout, sx, CZ dan T1/T2 untuk qubit fisik yang dipakai tiap rangkaian."""
    target, props = be.target, be.properties()

    def galat(gate, qargs):
        try:
            return target[gate][qargs].error
        except KeyError:
            return None

    def umur_us(fn, q):          # beberapa qubit tidak punya data T1/T2
        try:
            return fn(q) * 1e6
        except Exception:
            return None

    out = {"backend": be.name, "kalibrasi_terakhir": str(props.last_update_date),
           "rangkaian": {}}
    for c in isa:
        fisik = c.layout.final_index_layout()
        pasangan = sorted({tuple(c.find_bit(q).index for q in ins.qubits)
                           for ins in c.data if ins.operation.num_qubits == 2})
        out["rangkaian"][c.name] = {
            "qubit_fisik": fisik,
            "qubit": {q: {"readout_error": galat("measure", (q,)),
                          "sx_error": galat("sx", (q,)),
                          "T1_us": umur_us(props.t1, q),
                          "T2_us": umur_us(props.t2, q)} for q in fisik},
            "cz": {f"{a}-{b}": galat("cz", (a, b)) for a, b in pasangan},
        }
    return out


def jalankan(qpy_path, raw_path, deskripsi, catatan, shots=SHOTS, cal_path=None):
    """Kirim satu job berisi semua rangkaian di qpy_path, lalu simpan counts, kalibrasi, dan log."""
    if not os.path.exists(qpy_path):
        sys.exit(f"{qpy_path} belum ada. Jalankan transpilasi dulu (04 untuk inti, 07 untuk P1).")
    be = backend()
    with open(qpy_path, "rb") as f:
        isa = qpy.load(f)

    job = Sampler(mode=be).run(isa, shots=shots)
    waktu = datetime.now().isoformat(timespec="seconds")
    print(f"Job {job.job_id()} terkirim, menunggu hasil...")
    result = job.result()

    # counts disimpan apa adanya (q0 di kanan); dibalik saat analisis
    counts = {c.name: result[i].data.c.get_counts() for i, c in enumerate(isa)}
    os.makedirs(os.path.dirname(raw_path), exist_ok=True)
    with open(raw_path, "w") as f:
        json.dump({"job_id": job.job_id(), "backend": BACKEND, "shots": shots,
                   "waktu_kirim": waktu, "counts": counts}, f, indent=2)

    if cal_path:
        os.makedirs(os.path.dirname(cal_path), exist_ok=True)
        with open(cal_path, "w") as f:
            json.dump(kalibrasi(be, isa), f, indent=2)

    baru = not os.path.exists(LOG)
    no = 1
    if not baru:
        with open(LOG) as f:
            no = sum(1 for _ in f)          # baris header + n baris data -> nomor berikutnya
    with open(LOG, "a", newline="") as f:
        w = csv.writer(f)
        if baru:
            w.writerow(["no", "waktu", "job_id", "backend", "rangkaian", "shot",
                        "pemakaian_RU", "catatan"])
        w.writerow([no, waktu, job.job_id(), BACKEND, deskripsi, shots, "", catatan])

    print(f"Tersimpan: {raw_path}" + (f", {cal_path}" if cal_path else "") + f", {LOG}")
    print("Isi kolom pemakaian_RU dari dashboard IBM (Workloads).")
    for name, cnt in counts.items():
        top = max(cnt, key=cnt.get)
        print(f"{name:18s} paling sering: {top} ({cnt[top]}/{shots})")


def nomor_repetisi(maks=5):
    if len(sys.argv) != 2 or not sys.argv[1].isdigit() or not 1 <= int(sys.argv[1]) <= maks:
        sys.exit(f"Pakai: python {sys.argv[0]} <nomor repetisi 1-{maks}>")
    return int(sys.argv[1])
