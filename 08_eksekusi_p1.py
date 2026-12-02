import os, sys, csv, json
from datetime import datetime
from qiskit import qpy
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler

BACKEND = "ibm_kingston"
SHOTS = 4000

if len(sys.argv) != 2 or sys.argv[1] not in "12345":
    sys.exit("Pakai: python 08_eksekusi_p1.py <nomor repetisi 1-5>")
REP = int(sys.argv[1])

raw_path = f"data/raw/p1_rep{REP}.json"
cal_path = f"data/calibration/p1_rep{REP}_kalibrasi.json"
if os.path.exists(raw_path):
    sys.exit(f"{raw_path} sudah ada. Repetisi {REP} tidak dijalankan ulang.")

service = QiskitRuntimeService()
backend = service.backend(BACKEND)
with open("data/transpiled/isa_p1.qpy", "rb") as f:
    isa = qpy.load(f)

sampler = Sampler(mode=backend)
job = sampler.run(isa, shots=SHOTS)
waktu_kirim = datetime.now().isoformat(timespec="seconds")
print(f"P1 repetisi {REP}: job {job.job_id()} terkirim, menunggu hasil...")
result = job.result()

counts = {c.name: result[i].data.c.get_counts() for i, c in enumerate(isa)}
os.makedirs("data/raw", exist_ok=True)
with open(raw_path, "w") as f:
    json.dump({"rep": REP, "job_id": job.job_id(), "backend": BACKEND,
               "shots": SHOTS, "waktu_kirim": waktu_kirim,
               "counts": counts}, f, indent=2)

# ---------- kalibrasi qubit fisik yang dipakai ----------
target, props = backend.target, backend.properties()
def err(gate, qargs):
    try: return target[gate][qargs].error
    except Exception: return None
def coba(fn, q):
    try: return fn(q) * 1e6
    except Exception: return None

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
                      "T1_us": coba(props.t1, q), "T2_us": coba(props.t2, q)}
                  for q in fisik},
        "cz": {f"{a}-{b}": err("cz", (a, b)) for a, b in pasangan},
    }
os.makedirs("data/calibration", exist_ok=True)
with open(cal_path, "w") as f:
    json.dump(kal, f, indent=2)

# ---------- log (pemakaian_RU diisi manual dari dashboard) ----------
with open("log_eksekusi.csv") as r:
    no = sum(1 for _ in r)
with open("log_eksekusi.csv", "a", newline="") as f:
    csv.writer(f).writerow([no, waktu_kirim, job.job_id(), BACKEND,
                            "P1 n=4,5,6,8,10 (15 rangkaian)", SHOTS, "",
                            f"P1 repetisi {REP}"])

print(f"Tersimpan: {raw_path}, {cal_path}, log_eksekusi.csv")
print("Isi kolom pemakaian_RU dari dashboard IBM.")
for name, cnt in counts.items():
    top = max(cnt, key=cnt.get)
    print(f"{name:18s} paling sering: {top} ({cnt[top]})")