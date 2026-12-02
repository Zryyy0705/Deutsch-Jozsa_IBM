import os, sys, csv, json
from datetime import datetime
from qiskit import qpy
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler

BACKEND = "ibm_kingston"
SHOTS = 4000

# nomor repetisi dari argumen: python 06_eksekusi.py 1
if len(sys.argv) != 2 or sys.argv[1] not in "12345":
    sys.exit("Pakai: python 06_eksekusi.py <nomor repetisi 1-5>")
REP = int(sys.argv[1])

raw_path = f"data/raw/rep{REP}.json"
cal_path = f"data/calibration/rep{REP}_kalibrasi.json"
if os.path.exists(raw_path):
    sys.exit(f"{raw_path} sudah ada. Repetisi {REP} tidak dijalankan ulang.")

service = QiskitRuntimeService()
backend = service.backend(BACKEND)

with open("data/transpiled/isa_circuits.qpy", "rb") as f:
    isa = qpy.load(f)          # rangkaian & layout sama dengan job uji

# ---------- kirim job ----------
sampler = Sampler(mode=backend)
job = sampler.run(isa, shots=SHOTS)
waktu_kirim = datetime.now().isoformat(timespec="seconds")
print(f"Repetisi {REP}: job {job.job_id()} terkirim, menunggu hasil...")
result = job.result()

counts = {c.name: result[i].data.c.get_counts() for i, c in enumerate(isa)}
usage = job.usage()

os.makedirs("data/raw", exist_ok=True)
with open(raw_path, "w") as f:
    json.dump({"rep": REP, "job_id": job.job_id(), "backend": BACKEND,
               "shots": SHOTS, "waktu_kirim": waktu_kirim,
               "pemakaian_detik": usage, "counts": counts}, f, indent=2)

# ---------- kalibrasi qubit fisik yang dipakai ----------
target = backend.target
props = backend.properties()

def coba(fn, *a):
    try:
        return fn(*a)
    except Exception:
        return None

def err(gate, qargs):
    try:
        return target[gate][qargs].error
    except Exception:
        return None

kal = {"backend": BACKEND, "kalibrasi_terakhir": str(props.last_update_date),
       "rangkaian": {}}
for c in isa:
    fisik = c.layout.final_index_layout()
    pasangan = sorted({tuple(c.find_bit(q).index for q in ins.qubits)
                       for ins in c.data if ins.operation.num_qubits == 2})
    kal["rangkaian"][c.name] = {
        "qubit_fisik": fisik,
        "qubit": {q: {"readout_error": err("measure", (q,)),
                      "sx_error": err("sx", (q,)),
                      "T1_us": (coba(props.t1, q) or 0) * 1e6 or None,
                      "T2_us": (coba(props.t2, q) or 0) * 1e6 or None}
                  for q in fisik},
        "cz": {f"{a}-{b}": err("cz", (a, b)) for a, b in pasangan},
    }

os.makedirs("data/calibration", exist_ok=True)
with open(cal_path, "w") as f:
    json.dump(kal, f, indent=2)

# ---------- log ----------
baru = not os.path.exists("log_eksekusi.csv")
with open("log_eksekusi.csv", "a", newline="") as f:
    w = csv.writer(f)
    if baru:
        w.writerow(["no", "waktu", "job_id", "backend", "rangkaian",
                    "shot", "pemakaian_detik", "catatan"])
    with open("log_eksekusi.csv") as r:
        no = sum(1 for _ in r)
    w.writerow([no, waktu_kirim, job.job_id(), BACKEND,
                "D1-D4, J1-J4, P2 (11 rangkaian)", SHOTS, usage,
                f"repetisi {REP}"])

print(f"Selesai. Pemakaian: {usage} detik")
print(f"Tersimpan: {raw_path}, {cal_path}, log_eksekusi.csv")
for name, cnt in counts.items():
    print(f"{name:7s} {cnt}")