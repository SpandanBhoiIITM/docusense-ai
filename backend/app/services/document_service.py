import logging
import uuid

from fastapi import UploadFile
from sqlalchemy.orm import Session

from app.repositories.document_repository import DocumentRepository
from app.utils.s3_client import s3_client
from app.utils.validators import validate_upload, validate_file_size
from app.models.document import Document

logger = logging.getLogger(__name__)


class DocumentNotFoundError(Exception):
    pass


class DocumentAccessDeniedError(Exception):
    pass


class DocumentService:
    def __init__(self, db: Session):
        self.db = db
        self.repo = DocumentRepository(db)

    def upload(self, file: UploadFile, uploaded_by: uuid.UUID) -> Document:
        file_type = validate_upload(file)

        file.file.seek(0, 2)  # seek to end
        size_bytes = file.file.tell()
        file.file.seek(0)
        validate_file_size(size_bytes)

        s3_key = s3_client.build_key(uploaded_by, file.filename)
        s3_client.upload_fileobj(file.file, s3_key, file.content_type)

        document = self.repo.create(
            uploaded_by=uploaded_by,
            original_filename=file.filename,
            s3_key=s3_key,
            file_type=file_type,
            file_size_bytes=size_bytes,
        )
        logger.info("document.uploaded", extra={"document_id": str(document.id), "file_type": file_type})

        # Enqueue the processing pipeline. Imported here (not top-level) to
        # avoid a circular import: tasks_ocr imports services which would
        # import workers which imports tasks_ocr.
        from app.workers.tasks_ocr import process_document_task
        task = process_document_task.delay(str(document.id))
        self.repo.create_queue_entry(document_id=document.id, stage="ocr", celery_task_id=task.id)

        return document

    def get_document(self, document_id: uuid.UUID, requester_id: uuid.UUID, requester_role: str) -> Document:
        document = self.repo.get_by_id(document_id)
        if document is None:
            raise DocumentNotFoundError(f"Document {document_id} not found")

        # Analysts/Viewers can only see their own documents; Admin/Manager see all.
        if requester_role not in ("admin", "manager") and document.uploaded_by != requester_id:
            raise DocumentAccessDeniedError("You do not have access to this document")

        return document

    def get_download_url(self, document: Document) -> str:
        return s3_client.generate_presigned_url(document.s3_key)

    def list_documents(self, *, requester_id: uuid.UUID, requester_role: str,
                        status: str | None, category_id: int | None, page: int, page_size: int):
        # Ownership scoping happens here, once, rather than being re-implemented
        # per-endpoint — this is exactly the kind of rule that causes a security
        # bug if duplicated across multiple controller methods.
        scoped_user_id = None if requester_role in ("admin", "manager") else requester_id
        return self.repo.list_for_user(
            user_id=scoped_user_id, status=status, category_id=category_id,
            page=page, page_size=page_size,
        )

    def dashboard_counts(self, requester_id: uuid.UUID, requester_role: str) -> dict:
        scoped_user_id = None if requester_role in ("admin", "manager") else requester_id
        return self.repo.dashboard_counts(scoped_user_id)
