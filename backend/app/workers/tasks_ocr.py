import io
import logging
import uuid
from datetime import datetime, timezone

from app.workers.celery_app import celery_app
from app.database.session import SessionLocal
from app.repositories.document_repository import DocumentRepository
from app.utils.s3_client import s3_client
from app.ai.ocr_pipeline import run_ocr

logger = logging.getLogger(__name__)


@celery_app.task(
    name="tasks.process_document",
    bind=True,
    max_retries=2,
    default_retry_delay=30,
)
def process_document_task(self, document_id_str: str) -> None:
    """
    Full pipeline for one document: download from S3 -> OCR -> hand off to
    classification/extraction. Split into its own task (rather than one giant
    function) so OCR failures and classification failures are retried/observed
    independently, and so the 'ocr' vs 'classification' stage is visible in
    processing_queue for the dashboard.

    A fresh DB session is created per task (never reuse a session across
    Celery tasks) — SQLAlchemy sessions are not safe to share across the
    worker's task boundaries or process forks.
    """
    db = SessionLocal()
    document_id = uuid.UUID(document_id_str)
    repo = DocumentRepository(db)

    try:
        document = repo.get_by_id(document_id)
        if document is None:
            logger.error("ocr_task.document_not_found", extra={"document_id": document_id_str})
            return

        repo.update_status(document, "processing")
        document.processing_started_at = datetime.now(timezone.utc)
        db.commit()

        buffer = io.BytesIO()
        s3_client.download_fileobj(document.s3_key, buffer)
        file_bytes = buffer.getvalue()

        ocr_result = run_ocr(file_bytes, document.file_type)
        repo.save_ocr_result(document, ocr_text=ocr_result.text, detected_language=ocr_result.detected_language)

        # Hand off to classification/extraction in the same task rather than
        # a separate .delay() call — for MVP scale this avoids an extra queue
        # round-trip; if extraction latency becomes a bottleneck under load,
        # this is the natural split point for a second dedicated task.
        from app.services.classification_service import ClassificationService
        ClassificationService(db).classify_and_extract(document)

        document.processing_completed_at = datetime.now(timezone.utc)
        db.commit()

        from app.workers.tasks_extraction import send_completion_notification_task, build_embedding_task
        send_completion_notification_task.delay(document_id_str)
        if document.status != "failed":
            build_embedding_task.delay(document_id_str)

    except Exception as exc:
        logger.error("ocr_task.failed", extra={"document_id": document_id_str}, exc_info=exc)
        document = repo.get_by_id(document_id)
        if document:
            repo.update_status(document, "failed", error_message=str(exc)[:500])
        raise self.retry(exc=exc)

    finally:
        db.close()
