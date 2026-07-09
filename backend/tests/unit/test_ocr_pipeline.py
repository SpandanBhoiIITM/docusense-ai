import io

import pytest
from docx import Document as DocxDocument

from app.ai.ocr_pipeline import run_ocr, extract_from_docx


def _make_docx_bytes(paragraphs: list[str]) -> bytes:
    doc = DocxDocument()
    for p in paragraphs:
        doc.add_paragraph(p)
    buffer = io.BytesIO()
    doc.save(buffer)
    return buffer.getvalue()


def test_docx_extraction_returns_paragraph_text():
    file_bytes = _make_docx_bytes(["Invoice #1234", "Total: $500"])
    result = extract_from_docx(file_bytes)
    assert "Invoice #1234" in result.text
    assert "Total: $500" in result.text
    assert result.used_ocr is False


def test_run_ocr_dispatches_docx_correctly():
    file_bytes = _make_docx_bytes(["Resume of Jane Doe"])
    result = run_ocr(file_bytes, "docx")
    assert "Jane Doe" in result.text


def test_run_ocr_rejects_unsupported_type():
    with pytest.raises(ValueError):
        run_ocr(b"irrelevant", "exe")
