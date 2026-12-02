# Proyek D: Algoritma Deutsch–Jozsa × IBM QPU

Tugas besar EL4043 Teknologi dan Komputasi Kuantum (ITB, 2026). Kami
membandingkan simulasi ideal algoritma Deutsch–Jozsa dengan eksekusi di QPU
IBM `ibm_kingston` (Heron r2), lalu menganalisis sumber galatnya.

Repo: https://github.com/Zryyy0705/Deutsch-Jozsa_IBM

Penjelasan lengkap (isi tiap file, cara membaca rangkaian dan grafik, turunan
analitik) ada di `panduan_lengkap.pdf`.

## Isi repo

```
Deutsch-Jozsa_IBM/
├── analisis/   kode + data kelompok yang dipakai di laporan (eksekusi 20 Nov 2026)
├── latihan/    kode yang sama, data/log/hasil/figures masih kosong
├── panduan_lengkap.pdf
└── requirements.txt
```

- **analisis/** berisi data asli yang dianalisis di laporan: counts mentah
  (`data/raw`), kalibrasi (`data/calibration`), rangkaian hasil transpilasi
  (`data/transpiled`), `log_eksekusi.csv` beserta job ID, `hasil/hasil_analisis.xlsx`,
  dan `figures/`. Untuk memeriksa analisis cukup jalankan `03_simulasi.py` dan
  `09_luaran.py` di folder ini.
- **latihan/** untuk mencoba seluruh alur dari nol dengan akun IBM sendiri.
  Semua output masuk ke folder ini, jadi data di `analisis/` tidak berubah.

Kode di kedua folder identik.

## 1. Instalasi

Python 3.10–3.12 (kelompok memakai 3.11).

```powershell
git clone https://github.com/Zryyy0705/Deutsch-Jozsa_IBM.git
cd Deutsch-Jozsa_IBM
pip install -r requirements.txt
```

## 2. Setup akun IBM (setiap anggota, sekali saja)

Repo ini tidak berisi API key siapa pun. Setiap anggota memakai akun IBM
Quantum sendiri (plan Open gratis, kuota 10 RU per akun).

1. Buka https://quantum.cloud.ibm.com, daftar atau login dengan IBMid.
2. Buat **instance** dengan plan **Open**.
3. Di panel **Instances**, klik ikon salin di sebelah **CRN**
   (bentuknya diawali `crn:v1:bluemix:...`).
4. Di panel **API key**, klik **Create** lalu salin key-nya. Key hanya
   tampil sekali.
5. Buka `latihan/00_save_account.py`, ganti dua nilai `"xx"` dengan API key
   dan CRN, lalu jalankan:
   ```powershell
   cd latihan
   python 00_save_account.py
   ```
   Kredensial tersimpan di `C:\Users\NAMAKAMU\.qiskit\qiskit-ibm.json` dan
   berlaku untuk kedua folder.
6. Kembalikan file ke `"xx"` sebelum commit:
   ```powershell
   git checkout -- 00_save_account.py
   ```
7. Tes: `python 01_tes_koneksi.py` harus menampilkan `Terhubung.` dan daftar
   backend.

Kalau API key bocor, hapus key itu di dashboard (API key → View all), buat
yang baru, lalu ulangi langkah 5–6.

## 3. Mencoba di folder latihan

Jalankan berurutan dari dalam `latihan/`:

```powershell
cd latihan
python 03_simulasi.py          # simulasi ideal
python 04_transplasi.py        # transpilasi inti + P2 ke ibm_kingston
python 05_job_uji.py           # opsional, job uji 1000 shot
python 06_eksekusi.py 1        # ulangi untuk 2, 3, 4, 5
python 07_p1_siapkan.py        # simulasi + transpilasi Pengayaan P1
python 08_eksekusi_p1.py 1     # ulangi untuk 2, 3, 4, 5
python 09_luaran.py            # Excel + grafik
```

Satu putaran lengkap memakai sekitar 2,7 RU dari kuota akunmu
(job uji 0,08 RU, tiap job 06 sekitar 0,22 RU, tiap job 08 sekitar 0,29 RU).
`09_luaran.py` butuh kelima repetisi 06 dan 08.

Hasil latihan akan berbeda dari data di `analisis/`. QPU memberi counts acak
setiap kali dijalankan, dan kalibrasi IBM berubah setiap hari sehingga
transpiler bisa memilih qubit fisik lain.

## 4. Urutan script

| Script | Fungsi | Pakai kuota? | Output |
|---|---|---|---|
| `00_save_account.py` | simpan kredensial | tidak | `~/.qiskit/qiskit-ibm.json` |
| `01_tes_koneksi.py` | daftar backend | tidak | – |
| `02_cek_kalibrasi.py` | bandingkan 3 backend | tidak | – |
| `03_simulasi.py` | simulasi ideal | tidak | `sim_ideal.json` |
| `04_transplasi.py` | transpilasi inti + P2 | tidak | `data/transpiled/isa_circuits.qpy`, `ringkasan_transpilasi.csv` |
| `05_job_uji.py` | job uji 1000 shot | ya (0,08 RU) | `data/raw/job_uji.json`, log |
| `06_eksekusi.py N` | eksekusi inti + P2, N = 1..5 | ya (0,22 RU/job) | `data/raw/repN.json`, `data/calibration/repN_kalibrasi.json`, log |
| `07_p1_siapkan.py` | simulasi + transpilasi P1 | tidak | `data/sim_ideal_p1.json`, `data/transpiled/isa_p1.qpy` |
| `08_eksekusi_p1.py N` | eksekusi P1, N = 1..5 | ya (0,29 RU/job) | `data/raw/p1_repN.json`, `data/calibration/p1_repN_kalibrasi.json`, log |
| `09_luaran.py` | tabel & grafik laporan | tidak | `hasil/hasil_analisis.xlsx`, `figures/` |

`rangkaian.py` berisi definisi semua rangkaian dan fungsi bantu pembacaan hasil.
`qpu.py` berisi fungsi bersama untuk transpilasi, menjalankan job, menyimpan
kalibrasi, dan menulis log. Setiap file mencantumkan sumber dokumentasi
Qiskit/IBM di bagian atasnya.

Semua script menulis output-nya langsung. Menjalankan `04`–`08` di `analisis/`
akan menimpa data laporan dan memakai kuota; kalau itu terjadi, pulihkan dengan
`git checkout -- analisis/`.

## 5. Spesifikasi eksperimen (data di analisis/)

- Backend `ibm_kingston`, `optimization_level=1`, `seed_transpiler=42`
- 4000 shot per rangkaian, 5 repetisi
- Konvensi bitstring di analisis: q0 di kiri (counts Qiskit dibalik)
- Kuota dicatat dalam RU (Resource Unit) sesuai dashboard IBM

## 6. Verifikasi data

Setiap `job_id` di `analisis/log_eksekusi.csv` bisa dicek di dashboard IBM
(Workloads) milik akun yang menjalankannya, atau diambil ulang dengan
`QiskitRuntimeService().job(job_id).result()` (tidak memakai kuota), lalu
dibandingkan dengan `analisis/data/raw/*.json`.

## 7. Deklarasi AI

Kode, panduan, dan draf turunan analitik dibuat dengan bantuan Claude
(Anthropic). Kelompok memverifikasi hasil simulasi terhadap turunan analitik
(A_bal = 1) dan mencocokkan angka di Excel dengan hitungan manual dari data
mentah. Deklarasi lengkap ada di laporan.
