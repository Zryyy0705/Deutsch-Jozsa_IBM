from qiskit import QuantumCircuit

# Oracle (Modul D, Bagian 2.4); ancilla = q_n
def D1(qc, n): pass
def D2(qc, n): qc.x(n)
def D3(qc, n): qc.cx(0, n)
def D4(qc, n): qc.x(0); qc.cx(0, n); qc.x(0)
def J1(qc, n): pass
def J2(qc, n): qc.x(n)
def J3(qc, n): qc.cx(0, n)
def J4(qc, n):
    for i in range(n):
        qc.cx(i, n)

def dj_circuit(n, oracle, measure=True, name=None):
    qc = QuantumCircuit(n + 1, n, name=name)
    qc.x(n)
    qc.h(range(n + 1))
    oracle(qc, n)
    qc.h(range(n))
    if measure:
        qc.measure(range(n), range(n))
    return qc

# Pengayaan P2: phase oracle tanpa ancilla (n=3)
def P2_circuit(oracle_z, measure=True, name=None):
    qc = QuantumCircuit(3, 3, name=name)
    qc.h(range(3))
    for q in oracle_z:
        qc.z(q)
    qc.h(range(3))
    if measure:
        qc.measure(range(3), range(3))
    return qc

# Daftar rangkaian: kode -> (n, jenis, builder)
DAFTAR = {
    "D1": (1, "konstan",  lambda m: dj_circuit(1, D1, m, "D1")),
    "D2": (1, "konstan",  lambda m: dj_circuit(1, D2, m, "D2")),
    "D3": (1, "seimbang", lambda m: dj_circuit(1, D3, m, "D3")),
    "D4": (1, "seimbang", lambda m: dj_circuit(1, D4, m, "D4")),
    "J1": (3, "konstan",  lambda m: dj_circuit(3, J1, m, "J1")),
    "J2": (3, "konstan",  lambda m: dj_circuit(3, J2, m, "J2")),
    "J3": (3, "seimbang", lambda m: dj_circuit(3, J3, m, "J3")),
    "J4": (3, "seimbang", lambda m: dj_circuit(3, J4, m, "J4")),
    "P2_J1": (3, "konstan",  lambda m: P2_circuit([], m, "P2_J1")),
    "P2_J3": (3, "seimbang", lambda m: P2_circuit([0], m, "P2_J3")),
    "P2_J4": (3, "seimbang", lambda m: P2_circuit([0, 1, 2], m, "P2_J4")),
}

def semua_rangkaian(measure=True):
    return {kode: b(measure) for kode, (_, _, b) in DAFTAR.items()}