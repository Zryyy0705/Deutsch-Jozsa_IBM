import os, csv, json
from datetime import datetime
from qiskit import qpy
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler

BACKEND = "ibm_kingston"
SHOTS = 1000          # job uji: shot kecil dulu

service = QiskitRuntimeService()
backend = service.backend(BACKEND)

# pakai rangkaian ISA yang sudah ditranspilasi (layout sama dengan eksekusi utama)
with open("data/transpiled/isa_circuits.qpy", "rb") as f:
    isa = qpy.load(f)

sampler = Sampler(mode=backend)
job = sampler.run(isa, shots=SHOTS)
print(f"Job terkirim: {job.job_id()}  (menunggu antrian...)")

result = job.result()   # menunggu sampai selesai

# simpan counts mentah (bitstring masih little-endian Qiskit)
counts = {c.name: result[i].data.c.get_counts() for i, c in enumerate(isa)}
os.makedirs("data/raw", exist_ok=True)
with open("data/raw/job_uji.json", "w") as f:
    json.dump({"job_id": job.job_id(), "backend": BACKEND, "shots": SHOTS,
               "counts": counts}, f, indent=2)

usage = job.usage()     # pemakaian waktu QPU (detik)
print(f"\nPemakaian (job.usage): {usage} detik")
print("Cek juga kolom 'Usage' di dashboard IBM untuk nilai RU.\n")
for name, cnt in counts.items():
    print(f"{name:7s} {cnt}")

# catat ke log eksekusi
baru = not os.path.exists("log_eksekusi.csv")
with open("log_eksekusi.csv", "a", newline="") as f:
    w = csv.writer(f)
    if baru:
        w.writerow(["no", "waktu", "job_id", "backend", "rangkaian", "shot", "pemakaian_detik", "catatan"])
    w.writerow([1, datetime.now().isoformat(timespec="seconds"), job.job_id(),
                BACKEND, "D1-D4, J1-J4, P2 (11 rangkaian)", SHOTS, usage, "job uji"])
print("\nTersimpan: data/raw/job_uji.json & log_eksekusi.csv")