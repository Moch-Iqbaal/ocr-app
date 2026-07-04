# 📄 OCR Sederhana

Aplikasi web sederhana untuk mengekstrak teks dari **gambar** (.jpg, .jpeg, .png)
atau **PDF hasil scan**, menggunakan **Tesseract OCR**. Hasil ekstraksi bisa
langsung dilihat di layar dan didownload sebagai file `.txt`.

Cocok untuk: scan dokumen, foto struk/nota, hasil scan buku/artikel bertipe
teks cetak (**bukan tulisan tangan**).

---

## ✨ Fitur

- Upload gambar (`.jpg`, `.jpeg`, `.png`) atau PDF hasil scan
- Preprocessing otomatis (grayscale → denoise → binarization) agar OCR lebih akurat
- Dukungan PDF multi-halaman, hasil dipisah per halaman
- Pilihan bahasa OCR: **English (`eng`)**, **Indonesian (`ind`)**, atau **campuran (`eng+ind`)**
- Hasil OCR bisa didownload sebagai `.txt`
- Pesan error yang jelas jika file rusak, format tidak didukung, atau Tesseract belum terinstall

---

## 📁 Struktur Project

```
ocr_app/
├── app.py            # Entry point Streamlit (UI)
├── ocr_utils.py       # Logic inti: preprocessing, OCR, baca file, simpan hasil
├── requirements.txt   # Daftar dependency Python
├── output/             # Folder untuk hasil OCR yang disimpan (opsional)
└── README.md
```

---

## 🔧 1. Install Dependency Python

Disarankan pakai virtual environment agar tidak bentrok dengan package lain.

```bash
# (opsional tapi disarankan) buat virtual environment
python3 -m venv venv

# aktifkan venv
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows (cmd/PowerShell)

# install semua dependency
pip install -r requirements.txt
```

---

## 🔧 2. Install Tesseract OCR (WAJIB, diinstall terpisah dari `pip`)

`pytesseract` hanyalah wrapper Python — **binary Tesseract OCR-nya sendiri
harus diinstall manual di sistem operasi kamu.** Tanpa ini, aplikasi tidak
akan bisa menjalankan OCR sama sekali.

### Windows
1. Download installer dari: https://github.com/UB-Mannheim/tesseract/wiki
2. Jalankan installer, catat lokasi instalasi (biasanya `C:\Program Files\Tesseract-OCR`)
3. Tambahkan folder tersebut ke **PATH**, atau set manual di kode:
   ```python
   pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
   ```
4. Saat instalasi, centang **Additional language data** jika ingin bahasa Indonesia (`ind`)

### macOS
```bash
brew install tesseract
brew install tesseract-lang   # opsional, untuk semua bahasa termasuk Indonesia
```

### Linux (Debian/Ubuntu)
```bash
sudo apt-get update
sudo apt-get install -y tesseract-ocr
sudo apt-get install -y tesseract-ocr-ind   # opsional, untuk bahasa Indonesia
```

### Verifikasi instalasi
Setelah install, cek dari terminal:
```bash
tesseract --version
tesseract --list-langs
```
Pastikan `ind` muncul di daftar bahasa kalau kamu ingin OCR bahasa Indonesia.

---

## 🚀 3. Menjalankan Aplikasi

```bash
streamlit run app.py
```

Browser akan otomatis terbuka ke `http://localhost:8501`. Jika tidak, buka
manual URL tersebut.

---

## 📖 4. Contoh Penggunaan

1. Buka aplikasi di browser
2. Pilih bahasa OCR di sidebar (`eng`, `ind`, atau `eng+ind`)
3. Upload file gambar atau PDF hasil scan
4. Klik tombol **"🔍 Jalankan OCR"**
5. Tunggu proses selesai, hasil teks akan muncul di kotak text area
   - Jika PDF multi-halaman, hasil akan dipisah dengan header `----- Halaman N -----`
6. Klik **"⬇️ Download sebagai .txt"** untuk menyimpan hasil ke komputer,
   atau **"💾 Simpan juga ke folder output/"** untuk menyimpan langsung
   di folder project

---

## 🩺 5. Troubleshooting

### `Tesseract OCR tidak ditemukan di sistem ini`
Artinya binary Tesseract belum terinstall atau belum ada di PATH.
- Pastikan sudah mengikuti langkah instalasi Tesseract di atas sesuai OS kamu
- Cek dengan `tesseract --version` di terminal — jika error "command not found",
  berarti instalasi belum berhasil atau belum masuk PATH
- Di Windows, kalau tidak mau utak-atik PATH, set path manual langsung di
  `ocr_utils.py` (baris paling atas) dengan menambahkan:
  ```python
  import pytesseract
  pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
  ```

### `Gagal menjalankan Tesseract (lang='ind')... language pack belum terinstall`
Bahasa yang dipilih belum ada di sistem. Install language pack tambahan:
- Linux: `sudo apt-get install tesseract-ocr-ind`
- macOS: `brew install tesseract-lang`
- Windows: install ulang dan centang bahasa Indonesia, atau download file
  `.traineddata` dari https://github.com/tesseract-ocr/tessdata dan taruh
  di folder `tessdata` instalasi Tesseract

### `File bermasalah: Gagal membuka file gambar/PDF...`
File yang di-upload rusak, bukan format yang valid, atau ter-corrupt saat
transfer. Coba buka file tersebut dulu di aplikasi lain (image viewer/PDF
reader) untuk memastikan filenya baik-baik saja.

### Hasil OCR berantakan / banyak salah karakter
- Pastikan gambar cukup jelas resolusinya (idealnya scan minimal 200-300 DPI)
- Pastikan bahasa OCR yang dipilih sesuai isi dokumen
- Untuk foto (bukan hasil scan), pastikan pencahayaan cukup dan teks tidak miring/blur

### Streamlit tidak mau jalan / `ModuleNotFoundError`
Pastikan virtual environment sudah aktif dan `pip install -r requirements.txt`
sudah dijalankan tanpa error.

---

## ⚠️ Batasan

- Fokus untuk **teks cetak**, bukan tulisan tangan (handwriting)
- Akurasi OCR sangat tergantung kualitas gambar/scan input
- Untuk PDF dengan banyak halaman & resolusi tinggi, proses bisa memakan waktu
  beberapa detik per halaman

---

## 🔮 Roadmap (opsional, versi lanjutan)

Versi selanjutnya bisa dikembangkan menjadi **OCR + AI Summarizer**: hasil
scan → ekstraksi teks → otomatis diringkas menggunakan LLM.