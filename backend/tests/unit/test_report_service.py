from datetime import datetime, date, timezone
from types import SimpleNamespace

from openpyxl import load_workbook
import io

from app.services.report_service import ReportService


def _fake_document(filename="invoice.pdf", status="completed", category_id=None):
    return SimpleNamespace(
        original_filename=filename,
        status=status,
        file_type="pdf",
        category_id=category_id,
        created_at=datetime(2026, 1, 15, 10, 30, tzinfo=timezone.utc),
        processing_started_at=datetime(2026, 1, 15, 10, 30, tzinfo=timezone.utc),
        processing_completed_at=datetime(2026, 1, 15, 10, 30, 12, tzinfo=timezone.utc),
    )


def test_build_xlsx_contains_document_rows():
    service = ReportService.__new__(ReportService)  # bypass __init__ — no DB needed for pure rendering
    service.db = None
    service._category_name = lambda cid: "invoice"  # avoid DB lookup in this pure-rendering test

    documents = [_fake_document(), _fake_document(filename="resume.pdf", status="needs_review")]
    xlsx_bytes = service._build_xlsx(documents)

    wb = load_workbook(io.BytesIO(xlsx_bytes))
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))

    assert rows[0] == ("Filename", "Category", "Status", "File Type", "Uploaded At", "Processing Time (s)")
    assert rows[1][0] == "invoice.pdf"
    assert rows[2][0] == "resume.pdf"
    assert rows[2][2] == "needs_review"


def test_build_pdf_returns_nonempty_bytes():
    service = ReportService.__new__(ReportService)
    service.db = None

    documents = [_fake_document()]
    pdf_bytes = service._build_pdf(documents, date(2026, 1, 1), date(2026, 1, 31))

    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 100
