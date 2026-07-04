import io
import os
from datetime import datetime

import cv2
import numpy as np
import pytesseract
from PIL import Image 
import fitz  # PyMuPDF
 
class UnsupportedFileError(Exception):
    """Dilempar ketika tipe file yang di-upload tidak didukung."""
    pass


class CorruptFileError(Exception):
    """Dilempar ketika file tidak bisa dibuka/dibaca (rusak)."""
    pass


class TesseractNotAvailableError(Exception):
    """Dilempar ketika binary Tesseract OCR tidak ditemukan di sistem."""
    pass
 
def preprocess_image(image: np.ndarray) -> np.ndarray:
    """
    Melakukan preprocessing pada gambar agar teks lebih mudah dibaca Tesseract.

    Tahapan:
    1. Convert ke grayscale
    2. Denoise (mengurangi noise/bintik pada hasil scan)
    3. Threshold / binarization (Otsu) agar teks jadi hitam-putih tegas

    Args:
        image: gambar dalam format numpy array (BGR, hasil baca OpenCV/PIL->array)

    Returns:
        Gambar hasil preprocessing (binary, siap di-OCR)
    """
    if image is None or image.size == 0:
        raise CorruptFileError("Gambar kosong atau tidak valid untuk diproses.")

    # 1. Grayscale
    if len(image.shape) == 3:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        gray = image

    # 2. Denoise - menghilangkan noise kecil hasil scan/foto
    denoised = cv2.fastNlMeansDenoising(gray, h=10)

    # 3. Threshold - Otsu binarization, otomatis cari ambang batas terbaik
    _, binary = cv2.threshold(
        denoised, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
    )

    return binary

 
def ocr_image(image: np.ndarray, lang: str = "eng") -> str:
    """
    Menjalankan OCR pada satu gambar (numpy array) menggunakan pytesseract.

    Args:
        image: gambar (idealnya sudah melalui preprocess_image)
        lang: kode bahasa tesseract, contoh: "eng", "ind", "eng+ind"

    Returns:
        Teks hasil ekstraksi OCR.

    Raises:
        TesseractNotAvailableError: jika binary tesseract tidak ditemukan.
    """
    try:
        text = pytesseract.image_to_string(image, lang=lang)
    except pytesseract.pytesseract.TesseractNotFoundError:
        raise TesseractNotAvailableError(
            "Tesseract OCR tidak ditemukan di sistem. "
            "Pastikan Tesseract sudah terinstall dan ada di PATH."
        )
    except pytesseract.TesseractError as e:
        # Contoh kasus: language pack yang dipilih belum terinstall
        raise TesseractNotAvailableError(
            f"Gagal menjalankan Tesseract (lang='{lang}'). "
            f"Kemungkinan language pack belum terinstall. Detail: {e}"
        )
    return text.strip()

 
def process_image_file(file, lang: str = "eng") -> str:
    """
    Memproses satu file gambar yang di-upload (jpg/jpeg/png):
    baca -> preprocessing -> OCR.

    Args:
        file: file-like object (hasil st.file_uploader)
        lang: kode bahasa OCR

    Returns:
        Teks hasil OCR dari gambar tersebut.
    """
    try:
        pil_image = Image.open(file).convert("RGB")
    except Exception as e:
        raise CorruptFileError(f"Gagal membuka file gambar. File mungkin rusak. Detail: {e}")

    # Convert PIL Image -> numpy array (BGR agar konsisten dengan OpenCV)
    np_image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)

    processed = preprocess_image(np_image)
    text = ocr_image(processed, lang=lang)

    return text

 
def process_pdf_file(file, lang: str = "eng", dpi: int = 300) -> list[str]:
    """
    Memproses file PDF (bisa berisi banyak halaman):
    convert tiap halaman -> gambar -> preprocessing -> OCR.

    Args:
        file: file-like object (hasil st.file_uploader), harus PDF
        lang: kode bahasa OCR
        dpi: resolusi render halaman PDF (semakin tinggi, semakin jelas
             tapi semakin lambat)

    Returns:
        List berisi teks hasil OCR untuk setiap halaman, urut dari halaman 1.
    """
    try:
        pdf_bytes = file.read()
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    except Exception as e:
        raise CorruptFileError(f"Gagal membuka file PDF. File mungkin rusak atau bukan PDF valid. Detail: {e}")

    if doc.page_count == 0:
        raise CorruptFileError("File PDF tidak memiliki halaman.")

    # Zoom factor dihitung dari dpi (default PDF adalah 72 dpi)
    zoom = dpi / 72
    matrix = fitz.Matrix(zoom, zoom)

    page_texts = []
    for page_number in range(doc.page_count):
        page = doc.load_page(page_number)
        pix = page.get_pixmap(matrix=matrix)

        # Convert pixmap -> numpy array (RGB) -> BGR untuk OpenCV
        img_data = np.frombuffer(pix.samples, dtype=np.uint8).reshape(
            pix.height, pix.width, pix.n
        )
        if pix.n == 4:  # RGBA
            img_bgr = cv2.cvtColor(img_data, cv2.COLOR_RGBA2BGR)
        else:  # RGB
            img_bgr = cv2.cvtColor(img_data, cv2.COLOR_RGB2BGR)

        processed = preprocess_image(img_bgr)
        text = ocr_image(processed, lang=lang)
        page_texts.append(text)

    doc.close()
    return page_texts

 
def save_text_result(text: str, output_dir: str = "output", filename: str | None = None) -> str:
 
    os.makedirs(output_dir, exist_ok=True)

    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"ocr_result_{timestamp}.txt"

    if not filename.endswith(".txt"):
        filename += ".txt"

    filepath = os.path.join(output_dir, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(text)

    return filepath


def check_tesseract_available() -> bool:
    """Cek cepat apakah binary tesseract bisa ditemukan di sistem."""
    try:
        pytesseract.get_tesseract_version()
        return True
    except Exception:
        return False