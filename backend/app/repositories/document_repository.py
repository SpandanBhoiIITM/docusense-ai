import uuid

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.extraction import ProcessingQueue


class DocumentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, *, uploaded_by: uuid.UUID, original_filename: str, s3_key: str,
               file_type: str, file_size_bytes: int) -> Document:
        doc = Document(
            uploaded_by=uploaded_by,
            original_filename=original_filename,
            s3_key=s3_key,
            file_type=file_type,
            file_size_bytes=file_size_bytes,
            status="pending",
        )
        self.db.add(doc)
        self.db.commit()
        self.db.refresh(doc)
        return doc

    def get_by_id(self, document_id: uuid.UUID) -> Document | None:
        return self.db.execute(
            select(Document).where(Document.id == document_id)
        ).scalar_one_or_none()

    def list_for_user(
        self, *, user_id: uuid.UUID | None, status: str | None, category_id: int | None,
        page: int, page_size: int,
    ) -> tuple[list[Document], int]:
        """
        user_id=None means "no ownership filter" — used for Admin/Manager roles
        that can see across the org. Analysts always pass their own user_id.
        This filtering-by-role decision is made in the SERVICE layer, not here;
        the repository just applies whatever filters it's given.
        """
        stmt = select(Document)
        count_stmt = select(func.count()).select_from(Document)

        if user_id is not None:
            stmt = stmt.where(Document.uploaded_by == user_id)
            count_stmt = count_stmt.where(Document.uploaded_by == user_id)
        if status is not None:
            stmt = stmt.where(Document.status == status)
            count_stmt = count_stmt.where(Document.status == status)
        if category_id is not None:
            stmt = stmt.where(Document.category_id == category_id)
            count_stmt = count_stmt.where(Document.category_id == category_id)

        total = self.db.execute(count_stmt).scalar_one()
        stmt = stmt.order_by(Document.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        items = list(self.db.execute(stmt).scalars().all())
        return items, total

    def update_status(self, document: Document, status: str, error_message: str | None = None) -> None:
        document.status = status
        if error_message is not None:
            document.error_message = error_message
        self.db.commit()

    def save_ocr_result(self, document: Document, *, ocr_text: str, detected_language: str | None) -> None:
        document.ocr_text = ocr_text
        document.detected_language = detected_language
        self.db.commit()

    def set_category(self, document: Document, category_id: int) -> None:
        document.category_id = category_id
        self.db.commit()

    def create_queue_entry(self, *, document_id: uuid.UUID, stage: str, celery_task_id: str) -> ProcessingQueue:
        entry = ProcessingQueue(document_id=document_id, stage=stage, celery_task_id=celery_task_id, status="queued")
        self.db.add(entry)
        self.db.commit()
        return entry

    def dashboard_counts(self, user_id: uuid.UUID | None) -> dict:
        stmt = select(Document.status, func.count()).group_by(Document.status)
        if user_id is not None:
            stmt = stmt.where(Document.uploaded_by == user_id)
        rows = self.db.execute(stmt).all()
        counts = {status: count for status, count in rows}
        return {
            "total": sum(counts.values()),
            "pending": counts.get("pending", 0),
            "processing": counts.get("processing", 0),
            "completed": counts.get("completed", 0),
            "failed": counts.get("failed", 0),
            "needs_review": counts.get("needs_review", 0),
        }
