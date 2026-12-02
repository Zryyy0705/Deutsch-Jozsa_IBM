"""Pengayaan P1: simulasi ideal dan transpilasi n = 4, 5, 6, 8, 10 (oracle konstan, x0, paritas).
Tidak memakai kuota.

Sumber: Modul Proyek D, Bagian 4.2 (P1); hasil ideal = s untuk f(x) = s.x (Bernstein-Vazirani,
lihat analitik A5); kode Qiskit lihat rangkaian.py dan qpu.py.
"""
import json
from rangkaian import DAFTAR, KODE_P1, probs_ideal, buat
from qpu import transpilasi

ideal = {}
print(f"{'Kode':18s} {'Jenis':9s} Hasil ideal (q0 di kiri)")
for kode in KODE_P1:
    n, jenis, _ = DAFTAR[kode]
    ideal[kode] = {"n": n, "jenis": jenis, "probs": probs_ideal(kode)}
    print(f"{kode:18s} {jenis:9s} {ideal[kode]['probs']}")

with open("data/sim_ideal_p1.json", "w") as f:
    json.dump(ideal, f, indent=2)
print("Tersimpan: data/sim_ideal_p1.json\n")

transpilasi(buat(KODE_P1), "data/transpiled/isa_p1.qpy",
            "data/transpiled/ringkasan_transpilasi_p1.csv")
