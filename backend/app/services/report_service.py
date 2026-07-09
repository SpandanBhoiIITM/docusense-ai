"""
Report generation: queries documents in a date range and renders either an
Excel workbook or a simple PDF summary, then uploads the result to S3 and
records it in the `reports` table.

Kept synchronous (not a Celery task) for the MVP — report generation over a
bounded date range for one org is fast (seconds, not minutes). If report
scope grows to "entire company history" or scheduled bulk exports, this is
the natural point to move generation into tasks_reports.py and have the
endpoint return 202 + a report id the client polls, mirroring the document
upload pattern.
"""
import io
import uuid
from datetime import date, datetime, timezone

from openpyxl import Workbook
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.document import Document, Category
from app.models.notification import Report
from app.utils.s3_client import s3_client


class ReportService:
    def __init__(self, db: Session):
        self.db = db

    def _fetch_documents(self, start: date, end: date) -> list[Document]:
        stmt = (
            select(Document)
            .where(Document.created_at >= start, Document.created_at <= end)
            .order_by(Document.created_at.desc())
        )
        return list(self.db.execute(stmt).scalars().all())

    def _category_name(self, category_id: int | None) -> str:
        if category_id is None:
            return "uncategorized"
        category = self.db.get(Category, category_id)
        return category.name if category else "unknown"

    def _build_xlsx(self, documents: list[Document]) -> bytes:
        wb = Workbook()
        ws = wb.active
        ws.title = "Documents"
        ws.append(["Filename", "Category", "Status", "File Type", "Uploaded At", "Processing Time (s)"])

        for doc in documents:
            processing_time = None
            if doc.processing_started_at and doc.processing_completed_at:
                processing_time = round(
                    (doc.processing_completed_at - doc.processing_started_at).total_seconds(), 1
                )
            ws.append([
                doc.original_filename, self._category_name(doc.category_id), doc.status,
                doc.file_type, doc.created_at.strftime("%Y-%m-%d %H:%M"), processing_time,
            ])

        buffer = io.BytesIO()
        wb.save(buffer)
        return buffer.getvalue()

    def _build_pdf(self, documents: list[Document], start: date, end: date) -> bytes:
        buffer = io.BytesIO()
        c = canvas.Canvas(buffer, pagesize=letter)
        width, height = letter
        y = height - 50

        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, y, "DocuSense AI — Processing Report")
        y -= 25
        c.setFont("Helvetica", 10)
        c.drawString(50, y, f"Period: {start.isoformat()} to {end.isoformat()}")
        y -= 15
        c.drawString(50, y, f"Total documents: {len(documents)}")
        y -= 30

        status_counts: dict[str, int] = {}
        for doc in documents:
            status_counts[doc.status] = status_counts.get(doc.status, 0) + 1

        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Status Breakdown")
        y -= 18
        c.setFont("Helvetica", 10)
        for status_name, count in status_counts.items():
            c.drawString(60, y, f"{status_name}: {count}")
            y -= 14
            if y < 60:
                c.showPage()
                y = height - 50

        c.save()
        return buffer.getvalue()

    def generate(self, *, generated_by: uuid.UUID, report_type: str, file_format: str,
                 start: date, end: date) -> Report:
        documents = self._fetch_documents(start, end)

        if file_format == "xlsx":
            file_bytes = self._build_xlsx(documents)
            content_type = "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        elif file_format == "pdf":
            file_bytes = self._build_pdf(documents, start, end)
            content_type = "application/pdf"
        else:
            raise ValueError(f"Unsupported file_format: {file_format}")

        s3_key = f"reports/{generated_by}/{uuid.uuid4()}.{file_format}"
        s3_client.upload_fileobj(io.BytesIO(file_bytes), s3_key, content_type)

        report = Report(
            generated_by=generated_by, report_type=report_type, file_format=file_format,
            s3_key=s3_key, date_range_start=start, date_range_end=end,
        )
        self.db.add(report)
        self.db.commit()
        self.db.refresh(report)
        return report

    def get_download_url(self, report: Report) -> str:
        return s3_client.generate_presigned_url(report.s3_key)
