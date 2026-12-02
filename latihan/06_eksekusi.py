"""Eksekusi utama: 11 rangkaian (inti + P2) x 4000 shot, satu job per repetisi.
MEMAKAI KUOTA (~0,22 RU per job).

Pakai: python 06_eksekusi.py N   (N = 1..5)
Output: data/raw/repN.json, data/calibration/repN_kalibrasi.json, baris baru di log_eksekusi.csv

Sumber: Modul Proyek D, Bagian 5.2 (satu job per repetisi, shot sama, simpan kalibrasi);
kode Qiskit lihat qpu.py.
"""
from qpu import jalankan, nomor_repetisi

rep = nomor_repetisi(5)
jalankan("data/transpiled/isa_circuits.qpy", f"data/raw/rep{rep}.json",
         "D1-D4, J1-J4, P2 (11 rangkaian)", f"repetisi {rep}",
         cal_path=f"data/calibration/rep{rep}_kalibrasi.json")
