import json
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

# ---------- Oracle (modul D, Bagian 2.4) ----------
def D1(qc, n): pass                                   # f=0, konstan
def D2(qc, n): qc.x(n)                                # f=1, konstan
def D3(qc, n): qc.cx(0, n)                            # f=x, seimbang
def D4(qc, n): qc.x(0); qc.cx(0, n); qc.x(0)          # f=NOT x, seimbang

def J1(qc, n): pass                                   # f=0
def J2(qc, n): qc.x(n)                                # f=1
def J3(qc, n): qc.cx(0, n)                            # f=x0
def J4(qc, n):                                        # f=x0^x1^x2
    for i in range(n):
        qc.cx(i, n)

# ---------- Rangkaian DJ dengan ancilla q_n ----------
def dj_circuit(n, oracle, measure=True):
    qc = QuantumCircuit(n + 1, n)
    qc.x(n)
    qc.h(range(n + 1))
    oracle(qc, n)
    qc.h(range(n))
    if measure:
        qc.measure(range(n), range(n))
    return qc

# ---------- Pengayaan P2: phase oracle tanpa ancilla (n=3) ----------
def P2_circuit(oracle_z, measure=True):
    n = 3
    qc = QuantumCircuit(n, n)
    qc.h(range(n))
    for q in oracle_z:          # Z pada qubit yang relevan
        qc.z(q)
    qc.h(range(n))
    if measure:
        qc.measure(range(n), range(n))
    return qc

# ---------- Probabilitas ideal, dipetakan ke konvensi modul (q0 di kiri) ----------
def ideal_probs(qc_no_measure, n):
    sv = Statevector(qc_no_measure)
    p = sv.probabilities_dict(qargs=list(range(n)))   # kunci Qiskit: q_{n-1}...q0
    return {k[::-1]: round(v, 6) for k, v in p.items() if v > 1e-9}

def p_sukses(probs, n, jenis):
    p0 = probs.get("0" * n, 0.0)
    return p0 if jenis == "konstan" else 1 - p0

# ---------- Daftar rangkaian ----------
rangkaian = {
    "D1": (1, D1, "konstan"),  "D2": (1, D2, "konstan"),
    "D3": (1, D3, "seimbang"), "D4": (1, D4, "seimbang"),
    "J1": (3, J1, "konstan"),  "J2": (3, J2, "konstan"),
    "J3": (3, J3, "seimbang"), "J4": (3, J4, "seimbang"),
}
p2 = {
    "P2_J1": ([], "konstan"),
    "P2_J3": ([0], "seimbang"),
    "P2_J4": ([0, 1, 2], "seimbang"),
}

hasil = {}
print(f"{'Kode':7s} {'Jenis':9s} {'Distribusi ideal (q0 di kiri)':32s} P_sukses")
for kode, (n, orc, jenis) in rangkaian.items():
    pr = ideal_probs(dj_circuit(n, orc, measure=False), n)
    ps = p_sukses(pr, n, jenis)
    hasil[kode] = {"n": n, "jenis": jenis, "probs": pr, "P_sukses": ps}
    print(f"{kode:7s} {jenis:9s} {str(pr):32s} {ps:.3f}")

for kode, (zs, jenis) in p2.items():
    pr = ideal_probs(P2_circuit(zs, measure=False), 3)
    ps = p_sukses(pr, 3, jenis)
    hasil[kode] = {"n": 3, "jenis": jenis, "probs": pr, "P_sukses": ps}
    print(f"{kode:7s} {jenis:9s} {str(pr):32s} {ps:.3f}")

# ---------- Balanced accuracy ----------
def A_bal(kodes):
    k = [hasil[c]["P_sukses"] for c in kodes if hasil[c]["jenis"] == "konstan"]
    s = [hasil[c]["P_sukses"] for c in kodes if hasil[c]["jenis"] == "seimbang"]
    return 0.5 * (sum(k) / len(k) + sum(s) / len(s))

print(f"\nA_bal n=1 : {A_bal(['D1','D2','D3','D4']):.3f}")
print(f"A_bal n=3 : {A_bal(['J1','J2','J3','J4']):.3f}")
print(f"A_bal P2  : {A_bal(['P2_J1','P2_J3','P2_J4']):.3f}")

with open("sim_ideal.json", "w") as f:
    json.dump(hasil, f, indent=2)
print("\nTersimpan: sim_ideal.json")

# Gambar satu rangkaian sebagai contoh (untuk laporan)
print(dj_circuit(3, J4).draw())