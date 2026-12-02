# Proyek D — Algoritma Deutsch–Jozsa × IBM QPU

Tugas besar EL4043 Teknologi dan Komputasi Kuantum (ITB, 2026).
Membandingkan simulasi ideal algoritma Deutsch–Jozsa dengan eksekusi di QPU
IBM `ibm_kingston` (Heron r2), lalu menganalisis sumber galatnya.

Penjelasan lengkap (setup, isi tiap file, cara membaca rangkaian & grafik,
turunan analitik) ada di **`panduan_lengkap.pdf`**.

Repo: https://github.com/Zryyy0705/Deutsch-Jozsa_IBM

---

## 1. Instalasi

Python 3.10–3.12 (kelompok memakai 3.11).

```powershell
git clone https://github.com/Zryyy0705/Deutsch-Jozsa_IBM.git
cd Deutsch-Jozsa_IBM
pip install -r requirements.txt
python -c "import qiskit, qiskit_ibm_runtime; print(qiskit.__version__, qiskit_ibm_runtime.__version__)"
```
Harus muncul `2.6.2 0.52.1`.

Tes tanpa akun IBM:
```powershell
python 03_simulasi.py
```
Hasil benar: tiga baris `A_bal ... : 1.000`.

---

## 2. Setup akun IBM (setiap anggota, sekali saja)

Repo ini **tidak berisi API key siapa pun**. Setiap anggota memakai akun
IBM Quantum **sendiri** (plan Open gratis, kuota 10 RU per akun).

### 2.1 Buat akun dan ambil kredensial
1. Buka https://quantum.cloud.ibm.com dan daftar / login dengan IBMid.
2. Buat **instance** dengan plan **Open**.
3. Di dashboard, panel **Instances**: klik ikon salin di sebelah **CRN**.
   Bentuknya diawali `crn:v1:bluemix:...`.
4. Di panel **API key**: klik **Create**, beri nama, lalu salin key-nya.
   Key hanya ditampilkan **sekali**, simpan di tempat aman.

### 2.2 Isi `00_save_account.py`
Buka `00_save_account.py`, ganti dua nilai `"xx"`:
```python
TOKEN = "xx"   # <- tempel API key di sini
CRN = "xx"     # <- tempel CRN di sini
```
Lalu jalankan:
```powershell
python 00_save_account.py
```
Muncul `Kredensial tersimpan ...`. Kredensial kini ada di
`C:\Users\NAMAKAMU\.qiskit\qiskit-ibm.json` (di luar repo).

### 2.3 Kembalikan file ke "xx" (WAJIB sebelum commit)
```powershell
git checkout -- 00_save_account.py
```
atau edit manual sehingga `TOKEN` dan `CRN` kembali `"xx"`.
Cek dengan `git status`: `00_save_account.py` **tidak boleh** tercantum
sebagai *modified* saat kamu commit.

### 2.4 Tes koneksi
```powershell
python 01_tes_koneksi.py
```
Harus muncul `Terhubung.` dan daftar backend, termasuk `ibm_kingston`.

### Kalau kuota (RU) habis
Pakai akun anggota lain: ulangi 2.1–2.4 **di laptop yang akan menjalankan
script**. Tidak ada kode yang perlu diubah atau di-push, karena semua script
membaca kredensial dari `~/.qiskit/`, bukan dari repo.

### Kalau API key bocor
Hapus key di dashboard (API key → View all), buat yang baru, ulangi 2.2–2.3.

---

## 3. Urutan script

| Script | Fungsi | Pakai kuota? | Output |
|---|---|---|---|
| `00_save_account.py` | simpan kredensial | tidak | `~/.qiskit/qiskit-ibm.json` |
| `01_tes_koneksi.py` | daftar backend | tidak | – |
| `02_cek_kalibrasi.py` | bandingkan 3 backend | tidak | – |
| `03_simulasi.py` | simulasi ideal | tidak | `sim_ideal.json` |
| `04_transplasi.py` | transpilasi ke ibm_kingston | tidak | `data/transpiled/isa_circuits.qpy`, `ringkasan_transpilasi.csv` |
| `05_job_uji.py` | job uji 1000 shot | **ya** (0,08 RU) | `data/raw/job_uji.json`, log |
| `06_eksekusi.py N` | eksekusi inti + P2, N = 1..5 | **ya** (0,22 RU/job) | `data/raw/repN.json`, `data/calibration/repN_kalibrasi.json`, log |
| `07_p1_siapkan.py` | simulasi + transpilasi P1 | tidak | `data/sim_ideal_p1.json`, `data/transpiled/isa_p1.qpy` |
| `08_eksekusi_p1.py N` | eksekusi P1, N = 1..5 | **ya** (0,29 RU/job) | `data/raw/p1_repN.json`, `data/calibration/p1_repN_kalibrasi.json`, log |
| `09_luaran.py` | tabel & grafik laporan | tidak | `hasil/hasil_analisis.xlsx`, `figures/` |

`rangkaian.py` berisi definisi semua rangkaian dan di-import oleh script lain.

> **Data eksekusi sudah final** (`data/raw`, `data/calibration`,
> `log_eksekusi.csv`). Jangan jalankan ulang `04`–`08` tanpa kesepakatan
> kelompok. Yang aman dijalankan kapan saja: `01`, `02`, `03`, `09`.

---

## 4. Spesifikasi eksperimen

- Backend `ibm_kingston`, `optimization_level=1`, `seed_transpiler=42`
- 4000 shot per rangkaian, 5 repetisi
- Konvensi bitstring di analisis: **q0 di kiri** (counts Qiskit dibalik)
- Kuota dicatat dalam RU (Resource Unit) sesuai dashboard IBM

## 5. Verifikasi data

Setiap `job_id` di `log_eksekusi.csv` dapat dicek di dashboard IBM
(Workloads) atau diambil ulang dengan
`QiskitRuntimeService().job(job_id).result()` (tidak memakai kuota),
lalu dibandingkan dengan `data/raw/*.json`.

## 6. Deklarasi AI

Kode, panduan, dan draf turunan analitik dibuat dengan bantuan Claude
(Anthropic). Verifikasi oleh kelompok: hasil simulasi dicocokkan dengan
turunan analitik (A_bal = 1), angka di Excel dicocokkan dengan hitung manual
dari data mentah. Lihat deklarasi lengkap di laporan.
