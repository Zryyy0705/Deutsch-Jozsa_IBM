"""Definisi semua rangkaian Deutsch-Jozsa dan fungsi bantu untuk membaca hasilnya.

Dipakai oleh 03, 04, 07 dan 09 supaya simulasi, transpilasi dan analisis
memakai rangkaian yang sama persis.

Sumber:
- Oracle D1-D4, J1-J4, P1, P2: Modul Proyek D, Bagian 2.4 dan 4.2.
- Bentuk rangkaian DJ (X pada ancilla, H, oracle, H, ukur): Nielsen & Chuang,
  Quantum Computation and Quantum Information (2010), Bagian 1.4.4.
- QuantumCircuit: https://quantum.cloud.ibm.com/docs/api/qiskit/qiskit.circuit.QuantumCircuit
- Statevector.probabilities_dict:
  https://quantum.cloud.ibm.com/docs/api/qiskit/qiskit.quantum_info.Statevector
"""
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector


# ---------------------------------------------------------------- oracle
# Semua oracle menerima (qc, n); ancilla adalah qubit ke-n.
def konstan_0(qc, n):            # f(x) = 0
    pass

def konstan_1(qc, n):            # f(x) = 1
    qc.x(n)

def x0(qc, n):                   # f(x) = x0
    qc.cx(0, n)

def not_x0(qc, n):               # f(x) = NOT x0
    qc.x(0); qc.cx(0, n); qc.x(0)

def paritas(qc, n):              # f(x) = x0 XOR x1 XOR ... XOR x_{n-1}
    for i in range(n):
        qc.cx(i, n)


# ---------------------------------------------------------------- rangkaian
def dj_circuit(n, oracle, measure=True, name=None):
    """Deutsch-Jozsa dengan ancilla q_n: X(anc), H semua, oracle, H input, ukur input."""
    qc = QuantumCircuit(n + 1, n, name=name)
    qc.x(n)
    qc.h(range(n + 1))
    oracle(qc, n)
    qc.h(range(n))
    if measure:
        qc.measure(range(n), range(n))
    return qc


def p2_circuit(z_qubits, measure=True, name=None):
    """Pengayaan P2: phase oracle tanpa ancilla (n=3), oracle = Z pada z_qubits."""
    qc = QuantumCircuit(3, 3, name=name)
    qc.h(range(3))
    for q in z_qubits:
        qc.z(q)
    qc.h(range(3))
    if measure:
        qc.measure(range(3), range(3))
    return qc


# kode -> (n, jenis, pembuat rangkaian). Urutan ini = urutan di file .qpy.
DAFTAR = {
    "D1": (1, "konstan",  lambda m: dj_circuit(1, konstan_0, m, "D1")),
    "D2": (1, "konstan",  lambda m: dj_circuit(1, konstan_1, m, "D2")),
    "D3": (1, "seimbang", lambda m: dj_circuit(1, x0, m, "D3")),
    "D4": (1, "seimbang", lambda m: dj_circuit(1, not_x0, m, "D4")),
    "J1": (3, "konstan",  lambda m: dj_circuit(3, konstan_0, m, "J1")),
    "J2": (3, "konstan",  lambda m: dj_circuit(3, konstan_1, m, "J2")),
    "J3": (3, "seimbang", lambda m: dj_circuit(3, x0, m, "J3")),
    "J4": (3, "seimbang", lambda m: dj_circuit(3, paritas, m, "J4")),
    "P2_J1": (3, "konstan",  lambda m: p2_circuit([], m, "P2_J1")),
    "P2_J3": (3, "seimbang", lambda m: p2_circuit([0], m, "P2_J3")),
    "P2_J4": (3, "seimbang", lambda m: p2_circuit([0, 1, 2], m, "P2_J4")),
}

# Pengayaan P1: n besar, tiga oracle per n.
N_P1 = [4, 5, 6, 8, 10]
ORACLE_P1 = {"konstan": (konstan_0, "konstan"),
             "x0": (x0, "seimbang"),
             "paritas": (paritas, "seimbang")}
for _n in N_P1:
    for _nama, (_orc, _jenis) in ORACLE_P1.items():
        _kode = f"P1_n{_n}_{_nama}"
        DAFTAR[_kode] = (_n, _jenis, lambda m, n=_n, o=_orc, k=_kode: dj_circuit(n, o, m, k))

KODE_INTI = [k for k in DAFTAR if not k.startswith("P1")]   # D, J, P2
KODE_P1 = [k for k in DAFTAR if k.startswith("P1")]


def buat(kodes, measure=True):
    return [DAFTAR[k][2](measure) for k in kodes]


# ---------------------------------------------------------------- pembacaan hasil
def balik(counts):
    """Counts Qiskit (q0 di kanan) -> probabilitas dengan q0 di kiri, konvensi modul."""
    total = sum(counts.values())
    return {k[::-1]: v / total for k, v in counts.items()}


def probs_ideal(kode):
    """Distribusi ideal dari Statevector, q0 di kiri."""
    n = DAFTAR[kode][0]
    p = Statevector(DAFTAR[kode][2](False)).probabilities_dict(qargs=list(range(n)))
    return {k[::-1]: round(float(v), 6) for k, v in p.items() if v > 1e-9}


def p_sukses(probs, n, jenis):
    """Konstan: P(0..0). Seimbang: 1 - P(0..0)."""
    p0 = probs.get("0" * n, 0.0)
    return p0 if jenis == "konstan" else 1 - p0


def a_bal(p_konstan, p_seimbang):
    """Balanced accuracy dari daftar P_sukses oracle konstan dan seimbang."""
    return 0.5 * (sum(p_konstan) / len(p_konstan) + sum(p_seimbang) / len(p_seimbang))
