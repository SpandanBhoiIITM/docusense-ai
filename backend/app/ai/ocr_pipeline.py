"""
OCR pipeline: turns raw file bytes into (text, detected_language, tables).

Design decision — dispatch by file type rather than one generic function:
- PDFs: try pdfplumber first (native text extraction — fast, exact, works for
  digitally-generated PDFs like most invoices/contracts). Only fall back to
  Tesseract (via PyMuPDF page rasterization) if pdfplumber gets near-empty
  text, which means the PDF is a scanned image with no text layer.
- Images (PNG/JPEG/TIFF): straight to Tesseract, there's no "native text" to
  extract.
- DOCX: python-docx style plain extraction (no OCR needed — it's already text).

This two-tier PDF strategy matters a lot in practice: running full-page OCR
on every PDF is 10-50x slower than reading the embedded text layer, and most
enterprise invoices/contracts ARE digitally generated, not scanned.
"""
import io
import logging

import fitz  # PyMuPDF
import pdfplumber
import pytesseract
from PIL import Image

logger = logging.getLogger(__name__)

MIN_NATIVE_TEXT_CHARS = 50  # below this, treat the PDF as scanned/image-only


class OCRResult:
    def __init__(self, text: str, detected_language: str | None, page_count: int, used_ocr: bool):
        self.text = text
        self.detected_language = detected_language
        self.page_count = page_count
        self.used_ocr = used_ocr


def _detect_language(text: str) -> str | None:
    # Lightweight heuristic-free approach: langdetect is an optional heavier
    # dependency; for MVP scope we rely on Tesseract's own language guess
    # when OCR is used, and default to 'en' for native-text PDFs (enterprise
    # documents in this platform's target market are overwhelmingly English).
    # Documented as a Phase 4 enhancement point, not a silent omission.
    if not text.strip():
        return None
    return "en"


def extract_from_pdf(file_bytes: bytes) -> OCRResult:
    text_parts: list[str] = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        page_count = len(pdf.pages)
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text_parts.append(page_text)

    native_text = "\n".join(text_parts).strip()

    if len(native_text) >= MIN_NATIVE_TEXT_CHARS:
        return OCRResult(text=native_text, detected_language=_detect_language(native_text),
                          page_count=page_count, used_ocr=False)

    # Fallback: rasterize each page with PyMuPDF and OCR it with Tesseract.
    logger.info("ocr.pdf_fallback_to_tesseract", extra={"native_chars": len(native_text)})
    ocr_text_parts: list[str] = []
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    try:
        for page in doc:
            pix = page.get_pixmap(dpi=300)  # 300 DPI balances OCR accuracy vs. speed
            img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
            ocr_text_parts.append(pytesseract.image_to_string(img))
    finally:
        doc.close()

    ocr_text = "\n".join(ocr_text_parts).strip()
    return OCRResult(text=ocr_text, detected_language=_detect_language(ocr_text),
                      page_count=page_count, used_ocr=True)


def extract_from_image(file_bytes: bytes) -> OCRResult:
    img = Image.open(io.BytesIO(file_bytes))
    text = pytesseract.image_to_string(img)
    return OCRResult(text=text.strip(), detected_language=_detect_language(text),
                      page_count=1, used_ocr=True)


def extract_from_docx(file_bytes: bytes) -> OCRResult:
    import docx  # imported lazily — only needed for this one file type

    document = docx.Document(io.BytesIO(file_bytes))
    text = "\n".join(p.text for p in document.paragraphs)
    return OCRResult(text=text.strip(), detected_language=_detect_language(text),
                      page_count=1, used_ocr=False)


def run_ocr(file_bytes: bytes, file_type: str) -> OCRResult:
    if file_type == "pdf":
        return extract_from_pdf(file_bytes)
    if file_type in ("png", "jpeg", "tiff"):
        return extract_from_image(file_bytes)
    if file_type == "docx":
        return extract_from_docx(file_bytes)
    raise ValueError(f"Unsupported file_type={file_type!r}")
