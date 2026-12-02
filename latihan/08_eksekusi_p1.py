"""Eksekusi Pengayaan P1: 15 rangkaian x 4000 shot, satu job per repetisi.
MEMAKAI KUOTA (~0,29 RU per job).

Pakai: python 08_eksekusi_p1.py N   (N = 1..5)
Output: data/raw/p1_repN.json, data/calibration/p1_repN_kalibrasi.json, baris baru di log_eksekusi.csv

Sumber: sama dengan 06_eksekusi.py.
"""
from qpu import jalankan, nomor_repetisi

rep = nomor_repetisi(5)
jalankan("data/transpiled/isa_p1.qpy", f"data/raw/p1_rep{rep}.json",
         "P1 n=4,5,6,8,10 (15 rangkaian)", f"P1 repetisi {rep}",
         cal_path=f"data/calibration/p1_rep{rep}_kalibrasi.json")
