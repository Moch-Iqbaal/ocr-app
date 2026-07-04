import streamlit as st

from ocr_utils import (
    process_image_file,
    process_pdf_file,
    save_text_result,
    check_tesseract_available,
    UnsupportedFileError,
    CorruptFileError,
    TesseractNotAvailableError,
)
 
st.set_page_config(page_title="OCR Sederhana", page_icon="📄", layout="centered")

st.title("📄 OCR Sederhana")
st.write(
    "Upload gambar atau PDF hasil scan, lalu aplikasi akan mengekstrak "
    "teksnya menggunakan Tesseract OCR."
)
 
if not check_tesseract_available():
    st.error(
        "⚠️ Tesseract OCR tidak ditemukan di sistem ini.\n\n"
        "Aplikasi tidak bisa menjalankan OCR sampai Tesseract terinstall. "
        "Lihat README.md bagian instalasi Tesseract untuk OS kamu "
        "(Windows/macOS/Linux), lalu restart aplikasi ini."
    )
    st.stop()

st.sidebar.header("Pengaturan OCR")
lang_option = st.sidebar.selectbox(
    "Bahasa OCR",
    options=["eng", "ind", "eng+ind"],
    index=0,
    help=(
        "Pilih bahasa dokumen. 'eng+ind' berguna untuk dokumen campuran "
        "Inggris-Indonesia. Pastikan language pack terkait sudah "
        "terinstall di Tesseract (lihat README)."
    ),
)

st.sidebar.caption(
    "Catatan: aplikasi ini fokus untuk teks cetak (bukan tulisan tangan)."
) 
uploaded_file = st.file_uploader(
    "Upload file gambar atau PDF",
    type=["jpg", "jpeg", "png", "pdf"],
    accept_multiple_files=False,
)

if "ocr_text" not in st.session_state:
    st.session_state.ocr_text = None
if "ocr_filename_hint" not in st.session_state:
    st.session_state.ocr_filename_hint = "ocr_result"

if uploaded_file is not None:
    file_extension = uploaded_file.name.split(".")[-1].lower()

    run_ocr = st.button("🔍 Jalankan OCR", type="primary")

    if run_ocr:
        try:
            with st.spinner("Sedang memproses dan menjalankan OCR..."):
                if file_extension in ["jpg", "jpeg", "png"]:
                    # ---- Proses gambar tunggal ----
                    text = process_image_file(uploaded_file, lang=lang_option)
                    st.session_state.ocr_text = text

                elif file_extension == "pdf":
                    # ---- Proses PDF (bisa banyak halaman) ----
                    page_texts = process_pdf_file(uploaded_file, lang=lang_option)

                    # Gabungkan hasil semua halaman, dipisahkan header per halaman
                    combined_parts = []
                    for i, page_text in enumerate(page_texts, start=1):
                        header = f"----- Halaman {i} -----"
                        combined_parts.append(f"{header}\n{page_text}")
                    st.session_state.ocr_text = "\n\n".join(combined_parts)

                else:
                    # Seharusnya tidak tercapai karena sudah dibatasi 'type' di uploader,
                    # tapi tetap dijaga untuk keamanan.
                    raise UnsupportedFileError(
                        f"Format file '.{file_extension}' tidak didukung. "
                        "Gunakan .jpg, .jpeg, .png, atau .pdf."
                    )

            st.session_state.ocr_filename_hint = uploaded_file.name.rsplit(".", 1)[0]
            st.success("OCR selesai!")

        except UnsupportedFileError as e:
            st.error(f"Format tidak didukung: {e}")
        except CorruptFileError as e:
            st.error(f"File bermasalah: {e}")
        except TesseractNotAvailableError as e:
            st.error(f"Masalah Tesseract: {e}")
        except Exception as e:
            # Fallback untuk error tak terduga, tetap ditampilkan dengan jelas
            st.error(f"Terjadi kesalahan tak terduga: {e}")
 
if st.session_state.ocr_text:
    st.subheader("Hasil OCR")
    st.text_area("Teks hasil ekstraksi", st.session_state.ocr_text, height=400)

    col1, col2 = st.columns(2)

    with col1:
        # Download langsung dari memory, tidak wajib nyimpen ke disk dulu
        st.download_button(
            label="⬇️ Download sebagai .txt",
            data=st.session_state.ocr_text.encode("utf-8"),
            file_name=f"{st.session_state.ocr_filename_hint}.txt",
            mime="text/plain",
        )

    with col2:
        if st.button("💾 Simpan juga ke folder output/"):
            saved_path = save_text_result(
                st.session_state.ocr_text,
                filename=st.session_state.ocr_filename_hint,
            )
            st.info(f"Tersimpan di: {saved_path}")
elif uploaded_file is None:
    st.info("Silakan upload file gambar atau PDF untuk memulai.")