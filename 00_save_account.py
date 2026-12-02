"""
00_save_account.py  --  Simpan kredensial IBM Quantum di laptop kamu (sekali saja).

CARA PAKAI
1. Ganti "xx" di bawah dengan API key dan CRN milikmu sendiri
   (cara mendapatkannya: lihat README.md, bagian "Setup akun IBM").
2. Jalankan:  python 00_save_account.py
3. KEMBALIKAN isi file ini ke "xx" (atau hapus perubahanmu dengan
   `git checkout -- 00_save_account.py`) SEBELUM commit/push.
   Kredensial sudah tersimpan di ~/.qiskit/qiskit-ibm.json, jadi file ini
   tidak perlu berisi token lagi.

JANGAN PERNAH commit file ini dalam keadaan berisi token asli.
"""
from qiskit_ibm_runtime import QiskitRuntimeService

TOKEN = "xx"   # API key dari dashboard IBM Quantum (panel "API key" -> Create)
CRN = "xx"     # CRN instance (panel "Instances" -> ikon salin di sebelah "CRN")

if "xx" in (TOKEN, CRN):
    raise SystemExit("Isi TOKEN dan CRN dulu (ganti 'xx'). Lihat README.md.")

QiskitRuntimeService.save_account(
    channel="ibm_quantum_platform",
    token=TOKEN,
    instance=CRN,
    set_as_default=True,
    overwrite=True,
)
print("Kredensial tersimpan di ~/.qiskit/qiskit-ibm.json.")
print("Sekarang kembalikan TOKEN dan CRN di file ini menjadi 'xx'.")
