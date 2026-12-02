import numpy as np
from qiskit_ibm_runtime import QiskitRuntimeService

service = QiskitRuntimeService()

def ambil(fungsi, q):
    """Ambil properti qubit; kembalikan NaN bila datanya tidak ada."""
    try:
        return fungsi(q)
    except Exception:
        return np.nan

for name in ["ibm_fez", "ibm_kingston", "ibm_marrakesh"]:
    b = service.backend(name)
    t = b.target
    props = b.properties()
    n = b.num_qubits

    g2 = [v.error for v in t["cz"].values() if v and v.error is not None] if "cz" in t.operation_names else []
    ro = [ambil(props.readout_error, q) for q in range(n)]
    t1 = [ambil(props.t1, q) * 1e6 for q in range(n)]
    t2 = [ambil(props.t2, q) * 1e6 for q in range(n)]

    print(f"{name}")
    print(f"  median galat CZ     : {np.nanmedian(g2):.4f}")
    print(f"  median galat readout: {np.nanmedian(ro):.4f}")
    print(f"  median T1 / T2 (us) : {np.nanmedian(t1):.0f} / {np.nanmedian(t2):.0f}")
    print(f"  qubit tanpa data T2 : {int(np.isnan(t2).sum())}")
    print(f"  kalibrasi terakhir  : {props.last_update_date}\n")