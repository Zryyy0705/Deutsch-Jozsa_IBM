# Proyek D: Algoritma Deutsch–Jozsa × IBM QPU

Tugas besar EL4043 Teknologi dan Komputasi Kuantum (ITB, 2026). Kami
membandingkan simulasi ideal algoritma Deutsch–Jozsa dengan eksekusi di QPU
IBM `ibm_kingston` (Heron r2), lalu menganalisis sumber galatnya.

Repo: https://github.com/Zryyy0705/Deutsch-Jozsa_IBM

Penjelasan lengkap (isi tiap file, cara membaca rangkaian dan grafik, turunan
analitik) ada di `panduan_lengkap.pdf`.

## Kelompok

| Nama | NIM |
|---|---|
| Achmad Fadhil | 13223045 |
| Johanna Sekar Mumpuni | 13223061 |
| Fahrian Maulana Fazry Nuriady | 13223073 |
| Muhammad Falih Rosyidi | 13223095 |
| Ramadhan Abhinawa Herawanto | 13223096 |

## Deliverable

| Deliverable | Lokasi |
|---|---|
| Laporan (termasuk deklarasi kontribusi dan deklarasi AI) | `laporan/Laporan_Tubes_EL4043_DJ_IBM.pdf` |
| Kode | `analisis/*.py` (versi yang menghasilkan data laporan) |
| Data mentah hasil pengukuran | `analisis/data/raw/` (counts per job), `analisis/data/calibration/` (snapshot kalibrasi per job), `analisis/log_eksekusi.csv` (job ID dan pemakaian RU) |
| Video presentasi | lihat tautan di bawah |

Video presentasi: _tautan menyusul_

### Pemetaan lampiran laporan ke file

| Lampiran laporan | File di repo |
|---|---|
| A. Turunan analitik | `analisis/sim_ideal.json`, `analisis/data/sim_ideal_p1.json` (hasil simulasi yang dicocokkan) |
| B. Diagram rangkaian logis dan hasil transpilasi | `analisis/figures/rangkaian/`, `analisis/data/transpiled/` |
| C. Grafik batang per rangkaian | `analisis/figures/batang_*.png` |
| D. Data lengkap | `analisis/hasil/hasil_analisis.xlsx` |
| E. Contoh hitungan manual | `analisis/data/raw/rep1.json` (counts yang dipakai) |
| F. Log eksekusi | `analisis/log_eksekusi.csv` |

## Tujuan eksperimen

### Algoritma yang dipakai
Algoritma Deutsch–Jozsa menerima sebuah fungsi kotak hitam (oracle)
$f:\{0,1\}^n \to \{0,1\}$ yang dijanjikan **konstan** (keluarannya selalu 0
atau selalu 1) atau **seimbang** (separuh input memberi 0, separuh memberi 1).
Algoritma menentukan jenis fungsi itu dengan satu kali memanggil $f$; cara
klasik deterministik butuh sampai $2^{n-1}+1$ panggilan.

Cara membaca hasil ukur: bitstring $0\cdots0$ berarti konstan, bitstring lain
(termasuk $111$) berarti seimbang. Setiap shot adalah satu kali menebak.

### Yang sebenarnya diuji
Kebenaran algoritma ini sudah terbukti secara matematis, dan simulasi ideal
kami memberi hasil sempurna ($A_{\text{bal}}=1$). Eksperimen ini mengukur
seberapa andal QPU IBM yang nyata dan bising menjalankannya, lalu menjelaskan
sumber penyimpangannya dengan data kalibrasi dan transpilasi. Eksperimen ini
tidak dimaksudkan untuk menunjukkan keunggulan kuantum.

Metrik yang dipakai:

$$
P_{\text{sukses}} =
\begin{cases}
P(0\cdots0) & \text{oracle konstan}\\
1 - P(0\cdots0) & \text{oracle seimbang}
\end{cases}
\qquad
A_{\text{bal}} = \tfrac{1}{2}\left(\bar P^{\,\text{konstan}}_{\text{sukses}} + \bar P^{\,\text{seimbang}}_{\text{sukses}}\right)
$$

- $A_{\text{bal}}$ (balanced accuracy) bernilai 1 untuk perangkat ideal dan
  0,5 untuk tebakan acak atau satu query klasik.
- $P(\text{benar persis})$ adalah peluang muncul bitstring jawaban ideal
  (misalnya J4 → $111$). Besaran ini lebih peka terhadap galat daripada
  $P_{\text{sukses}}$.
- $\mathrm{TVD}(p,q)=\tfrac{1}{2}\sum_x |p_x-q_x|$ adalah jarak antara
  distribusi hasil QPU $p$ dan simulasi ideal $q$.

### Rangkaian yang dijalankan
| Kelompok | $n$ | Oracle | Gunanya |
|---|---|---|---|
| D1–D4 | 1 | konstan ×2, seimbang ×2 | kasus terkecil (algoritma Deutsch) |
| J1–J4 | 3 | konstan ×2, $x_0$ (1 CNOT), paritas (3 CNOT) | membandingkan 0, 1, dan 3 gerbang 2-qubit |
| P2 (pengayaan) | 3 | fungsi yang sama dengan J1/J3/J4, ditulis sebagai gerbang $Z$ tanpa ancilla | efek menghilangkan gerbang 2-qubit |
| P1 (pengayaan) | 4–10 | konstan, $x_0$, paritas | perubahan keandalan saat $n$ bertambah |

Semua dijalankan di `ibm_kingston`, 4000 shot, 5 repetisi.

### Pertanyaan yang dijawab di analisis
1. **Ideal vs QPU.** Seberapa jauh $P_{\text{sukses}}$, $P(\text{benar persis})$,
   dan $A_{\text{bal}}$ dari nilai ideal 1?
2. **QPU vs acuan 0,5.** Apakah $A_{\text{bal}}>0{,}5$ dengan selisih yang jauh
   lebih besar dari ketidakpastiannya ($\mathrm{SE}=\mathrm{SD}/\sqrt{5}$ dari
   5 repetisi)?
3. **Konsistensi antar-repetisi.** Apakah SD antar-repetisi mendekati derau
   shot $\sigma_{\text{shot}}=\sqrt{P(1-P)/N}$, atau lebih besar karena kondisi
   perangkat berubah antar-job?
4. **Sumber galat.** Apakah galat naik seiring jumlah gerbang CZ setelah
   transpilasi (oracle konstan 0 CZ, J3 1 CZ, J4 3 CZ, paritas $n=10$ 34 CZ),
   dan seberapa besar kontribusi galat readout, galat CZ, dan $T_1/T_2$ dari
   data kalibrasi qubit fisik yang dipakai?
5. **Pengaruh $n$.** Bagaimana keandalan berubah dari $n=1$ sampai $n=10$, dan
   mengapa oracle paritas $n\ge4$ membutuhkan SWAP di topologi heavy-hex?

### Ringkasan hasil
- $A_{\text{bal}}$ tetap sekitar 0,98 untuk semua $n$ ($n=1$: 0,9866;
  $n=3$: 0,9889; $n=10$: 0,9774), jauh di atas 0,5 dengan SE sekitar 0,0005.
- $P(\text{benar persis})$ oracle paritas turun dari 0,93 ($n=3$, 3 CZ) ke
  0,64 ($n=10$, 34 CZ). Jumlah CZ bertambah cepat karena SWAP yang disisipkan
  transpiler.
- $A_{\text{bal}}$ tetap tinggi walaupun $P(\text{benar persis})$ turun, karena
  hasil salah pada oracle seimbang jarang tepat jatuh ke $0\cdots0$ dan tetap
  terhitung "seimbang".
- Tanpa ancilla dan gerbang CZ (P2), $P(111)$ naik dari 0,930 ke 0,957.

Angka lengkap ada di `analisis/hasil/hasil_analisis.xlsx`, dan pembahasannya
di laporan.

## Isi repo

```
Deutsch-Jozsa_IBM/
├── laporan/    laporan akhir (PDF)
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
