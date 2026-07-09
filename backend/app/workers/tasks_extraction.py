import logging
import uuid

from app.workers.celery_app import celery_app
from app.database.session import SessionLocal
from app.repositories.document_repository import DocumentRepository
from app.models.notification import Notification

logger = logging.getLogger(__name__)


@celery_app.task(name="tasks.send_completion_notification")
def send_completion_notification_task(document_id_str: str) -> None:
    """
    Separated from the OCR/extraction task so a notification failure (e.g.
    a DB hiccup writing the Notification row) never rolls back or blocks the
    actual document processing result — the document is already
    completed/failed regardless of whether we successfully notify about it.
    """
    db = SessionLocal()
    try:
        document = DocumentRepository(db).get_by_id(uuid.UUID(document_id_str))
        if document is None:
            return

        notif_type = "processing_failed" if document.status == "failed" else "processing_complete"
        title = (
            f"Processing failed: {document.original_filename}"
            if document.status == "failed"
            else f"Processing complete: {document.original_filename}"
        )
        message = document.error_message if document.status == "failed" else (
            f"Your document has been processed and is ready for review."
        )

        db.add(Notification(
            user_id=document.uploaded_by, type=notif_type, title=title, message=message,
        ))
        db.commit()

        # Email delivery (SMTP) is intentionally a stub here — wiring a real
        # SMTP send belongs with the notification_service in Phase 2C once
        # email verification/password reset (which need the same SMTP client)
        # are built, so we build the SMTP client once and reuse it.
        logger.info("notification.created", extra={"document_id": document_id_str, "type": notif_type})

    finally:
        db.close()


@celery_app.task(name="tasks.build_embedding")
def build_embedding_task(document_id_str: str) -> None:
    """
    Runs after classification/extraction completes. Embeds the extraction's
    summary (not the raw OCR text) — the summary is denser and more
    semantically representative per token, which produces better nearest-
    neighbor search results than embedding a long noisy OCR dump.
    """
    from app.database.session import SessionLocal
    from app.repositories.document_repository import DocumentRepository
    from app.repositories.extraction_repository import ExtractionRepository
    from app.ai.embeddings import embed_text
    from app.ai.vector_store import vector_store

    db = SessionLocal()
    try:
        document = DocumentRepository(db).get_by_id(uuid.UUID(document_id_str))
        if document is None:
            return

        extraction_repo = ExtractionRepository(db)
        extraction = extraction_repo.get_by_document_id(document.id)
        if extraction is None or not extraction.summary:
            logger.info("embedding_task.no_extraction_or_summary", extra={"document_id": document_id_str})
            return

        vector = embed_text(extraction.summary)
        vector_store.add(str(extraction.id), vector)
        extraction_repo.set_embedding_vector_id(extraction, str(extraction.id))
        logger.info("embedding_task.completed", extra={"document_id": document_id_str})

    except Exception as exc:
        # Semantic search is an enhancement, not core functionality — a failed
        # embedding must never mark the document itself as failed. The
        # document stays "completed"; it's just not semantically searchable.
        logger.error("embedding_task.failed", extra={"document_id": document_id_str}, exc_info=exc)
    finally:
        db.close()
