"""Tes koneksi ke IBM Quantum dan tampilkan QPU yang bisa dipakai akunmu. Tidak memakai kuota.

Sumber:
- Memuat kredensial tersimpan: https://quantum.cloud.ibm.com/docs/guides/initialize-account
- QiskitRuntimeService.backends(): https://quantum.cloud.ibm.com/docs/api/qiskit-ibm-runtime/qiskit-runtime-service
- Daftar QPU yang tersedia: https://quantum.cloud.ibm.com/docs/guides/get-qpu-information
"""
from qiskit_ibm_runtime import QiskitRuntimeService

service = QiskitRuntimeService()          # membaca ~/.qiskit/qiskit-ibm.json
print("Terhubung.\n")
for b in service.backends(simulator=False, operational=True):
    print(f"{b.name:15s} qubit={b.num_qubits:4d}  antrian={b.status().pending_jobs}")
