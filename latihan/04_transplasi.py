"""Transpilasi rangkaian inti + P2 ke ibm_kingston. Tidak memakai kuota.

File .qpy dipakai ulang oleh 05 dan 06 supaya semua repetisi memakai qubit fisik yang sama.
Menjalankan ulang script ini akan menimpa file .qpy dengan hasil transpilasi baru.

Sumber: lihat qpu.py (transpile guide, generate_preset_pass_manager, qpy).
"""
from rangkaian import KODE_INTI, buat
from qpu import transpilasi

transpilasi(buat(KODE_INTI), "data/transpiled/isa_circuits.qpy",
            "data/transpiled/ringkasan_transpilasi.csv")
