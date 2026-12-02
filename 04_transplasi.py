import os, csv, json
from qiskit import qpy
from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService
from rangkaian import semua_rangkaian

BACKEND = "ibm_kingston"
SEED = 42   # seed tetap agar transpilasi bisa direproduksi

service = QiskitRuntimeService()
backend = service.backend(BACKEND)
pm = generate_preset_pass_manager(backend=backend, optimization_level=1,
                                  seed_transpiler=SEED)

circs = semua_rangkaian(measure=True)
isa = pm.run(list(circs.values()))

os.makedirs("data/transpiled", exist_ok=True)
rows = []
print(f"{'Kode':7s} {'Depth':>5s} {'2q':>3s}  Qubit fisik (virtual q0..qn)  Ops")
for kode, c in zip(circs, isa):
    n2q = sum(1 for ins in c.data if ins.operation.num_qubits == 2)
    fisik = c.layout.final_index_layout()
    ops = dict(c.count_ops())
    rows.append({"kode": kode, "depth": c.depth(), "gerbang_2q": n2q,
                 "qubit_fisik": fisik, "ops": json.dumps(ops)})
    print(f"{kode:7s} {c.depth():5d} {n2q:3d}  {str(fisik):28s} {ops}")

# simpan rangkaian ISA agar eksekusi memakai layout yang sama persis
with open("data/transpiled/isa_circuits.qpy", "wb") as f:
    qpy.dump(isa, f)
with open("data/transpiled/ringkasan_transpilasi.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=rows[0].keys())
    w.writeheader(); w.writerows(rows)

print(f"\nBackend: {BACKEND}, optimization_level=1, seed={SEED}")
print("Tersimpan: data/transpiled/isa_circuits.qpy & ringkasan_transpilasi.csv")