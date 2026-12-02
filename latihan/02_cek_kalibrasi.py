"""Bandingkan median kualitas qubit di beberapa backend untuk memilih yang dipakai. Tidak memakai kuota.

Sumber:
- backend.target (galat gerbang) dan backend.properties() (readout, T1, T2):
  https://quantum.cloud.ibm.com/docs/guides/get-qpu-information
- Arti tiap besaran kalibrasi: https://quantum.cloud.ibm.com/docs/guides/qpu-information
"""
import numpy as np
from qiskit_ibm_runtime import QiskitRuntimeService

BACKENDS = ["ibm_fez", "ibm_kingston", "ibm_marrakesh"]
service = QiskitRuntimeService()


def per_qubit(fn, n):
    """Nilai properti untuk semua qubit; NaN kalau datanya kosong (qubit rusak/belum dikalibrasi)."""
    out = []
    for q in range(n):
        try:
            out.append(fn(q))
        except Exception:
            out.append(np.nan)
    return np.array(out, dtype=float)


for name in BACKENDS:
    b = service.backend(name)
    props = b.properties()
    cz = [v.error for v in b.target["cz"].values() if v and v.error is not None]
    ro = per_qubit(props.readout_error, b.num_qubits)
    t1 = per_qubit(props.t1, b.num_qubits) * 1e6
    t2 = per_qubit(props.t2, b.num_qubits) * 1e6

    print(name)
    print(f"  median galat CZ     : {np.median(cz):.4f}")
    print(f"  median galat readout: {np.nanmedian(ro):.4f}")
    print(f"  median T1 / T2 (us) : {np.nanmedian(t1):.0f} / {np.nanmedian(t2):.0f}")
    print(f"  qubit tanpa data T2 : {int(np.isnan(t2).sum())}")
    print(f"  kalibrasi terakhir  : {props.last_update_date}\n")
