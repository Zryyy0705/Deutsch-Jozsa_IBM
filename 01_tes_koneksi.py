from qiskit_ibm_runtime import QiskitRuntimeService

service = QiskitRuntimeService()
print("Terhubung.\n")

for b in service.backends(simulator=False, operational=True):
    print(f"{b.name:15s} qubit={b.num_qubits:4d}  antrian={b.status().pending_jobs}")