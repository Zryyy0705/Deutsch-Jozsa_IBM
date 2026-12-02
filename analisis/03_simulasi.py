"""Simulasi ideal (tanpa noise) semua rangkaian inti dan P2. Tidak butuh akun IBM.

Hasil yang benar: setiap rangkaian punya satu bitstring dengan peluang 1,
dan A_bal = 1 untuk n=1, n=3, dan P2 (cocokkan dengan turunan analitik A2-A5).

Sumber:
- Statevector: https://quantum.cloud.ibm.com/docs/api/qiskit/qiskit.quantum_info.Statevector
- Definisi P_sukses dan A_bal: Modul Proyek D, Bagian 2.5.
"""
import json
from rangkaian import DAFTAR, KODE_INTI, probs_ideal, p_sukses, a_bal

hasil = {}
print(f"{'Kode':7s} {'Jenis':9s} {'Distribusi ideal (q0 di kiri)':32s} P_sukses")
for kode in KODE_INTI:
    n, jenis, _ = DAFTAR[kode]
    pr = probs_ideal(kode)
    hasil[kode] = {"n": n, "jenis": jenis, "probs": pr, "P_sukses": p_sukses(pr, n, jenis)}
    print(f"{kode:7s} {jenis:9s} {str(pr):32s} {hasil[kode]['P_sukses']:.3f}")


def a_bal_ideal(kodes):
    ps = {j: [hasil[k]["P_sukses"] for k in kodes if hasil[k]["jenis"] == j]
          for j in ("konstan", "seimbang")}
    return a_bal(ps["konstan"], ps["seimbang"])


print(f"\nA_bal n=1 : {a_bal_ideal(['D1', 'D2', 'D3', 'D4']):.3f}")
print(f"A_bal n=3 : {a_bal_ideal(['J1', 'J2', 'J3', 'J4']):.3f}")
print(f"A_bal P2  : {a_bal_ideal(['P2_J1', 'P2_J3', 'P2_J4']):.3f}")

with open("sim_ideal.json", "w") as f:
    json.dump(hasil, f, indent=2)
print("\nTersimpan: sim_ideal.json\n")
print(DAFTAR["J4"][2](True).draw())       # contoh diagram untuk laporan
