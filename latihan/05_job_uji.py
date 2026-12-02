"""Job uji kecil (11 rangkaian x 1000 shot) untuk mengukur pemakaian kuota. MEMAKAI KUOTA (~0,08 RU).

Hasilnya tidak dipakai di analisis utama karena jumlah shot berbeda.

Sumber: lihat qpu.py (Sampler quickstart, Sampler inputs and outputs).
"""
from qpu import jalankan

jalankan("data/transpiled/isa_circuits.qpy", "data/raw/job_uji.json",
         "D1-D4, J1-J4, P2 (11 rangkaian)", "job uji", shots=1000)
