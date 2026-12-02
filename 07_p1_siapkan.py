import os, csv, json
from qiskit import qpy
from qiskit.quantum_info import Statevector
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService
from rangkaian import dj_circuit

BACKEND = "ibm_kingston"
SEED = 42
N_LIST = [4, 5, 6, 8, 10]

# Oracle Pengayaan P1 (modul D, Bagian 4.2)
def konstan(qc, n): pass                     # f = 0
def x0(qc, n): qc.cx(0, n)                   # f = x0 (1 CNOT)
def paritas(qc, n):                          # f = x0 ^ ... ^ x_{n-1} (n CNOT)
    for i in range(n):
        qc.cx(i, n)

ORACLE = {"konstan": (konstan, "konstan"),
          "x0":      (x0, "seimbang"),
          "paritas": (paritas, "seimbang")}

circs, ideal = [], {}
print(f"{'Kode':18s} {'Jenis':9s} Hasil ideal (q0 di kiri)")
for n in N_LIST:
    for nama, (orc, jenis) in ORACLE.items():
        kode = f"P1_n{n}_{nama}"
        circs.append(dj_circuit(n, orc, measure=True, name=kode))
        sv = Statevector(dj_circuit(n, orc, measure=False))
        p = sv.probabilities_dict(qargs=list(range(n)))
        pr = {k[::-1]: round(float(v), 6) for k, v in p.items() if v > 1e-9}
        ideal[kode] = {"n": n, "jenis": jenis, "probs": pr}
        print(f"{kode:18s} {jenis:9s} {pr}")

os.makedirs("data", exist_ok=True)
with open("data/sim_ideal_p1.json", "w") as f:
    json.dump(ideal, f, indent=2)

# ---------- transpilasi ----------
service = QiskitRuntimeService()
backend = service.backend(BACKEND)
pm = generate_preset_pass_manager(backend=backend, optimization_level=1,
                                  seed_transpiler=SEED)
isa = pm.run(circs)

rows = []
print(f"\n{'Kode':18s} {'Depth':>5s} {'2q':>3s}  Qubit fisik")
for c in isa:
    n2q = sum(1 for ins in c.data if ins.operation.num_qubits == 2)
    fisik = c.layout.final_index_layout()
    rows.append({"kode": c.name, "depth": c.depth(), "gerbang_2q": n2q,
                 "qubit_fisik": fisik, "ops": json.dumps(dict(c.count_ops()))})
    print(f"{c.name:18s} {c.depth():5d} {n2q:3d}  {fisik}")

os.makedirs("data/transpiled", exist_ok=True)
with open("data/transpiled/isa_p1.qpy", "wb") as f:
    qpy.dump(isa, f)
with open("data/transpiled/ringkasan_transpilasi_p1.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader(); w.writerows(rows)

print("\nTersimpan: data/sim_ideal_p1.json, data/transpiled/isa_p1.qpy, "
      "ringkasan_transpilasi_p1.csv")