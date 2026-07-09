"""
Orchestrates classification + extraction for a single document. Deliberately
framework-agnostic (no FastAPI imports) so it can be called from a Celery
task, a management script, or a future batch-reprocessing job identically.
"""
import logging

from sqlalchemy.orm import Session

from app.repositories.document_repository import DocumentRepository
from app.repositories.extraction_repository import ExtractionRepository
from app.models.document import Category
from app.ai.classifier import classify_document
from app.ai.extractor import extract_fields
from app.models.document import Document

logger = logging.getLogger(__name__)

# Below this confidence, route to manual review instead of auto-approving —
# this is what makes the platform trustworthy for actual business use: low-
# confidence extractions get a human in the loop rather than silently
# populating a downstream system with a guess.
CONFIDENCE_THRESHOLD = 0.75


def determine_review_status(extraction_confidence: float, classification_confidence: float) -> str:
    """
    Pure decision function, deliberately separated from classify_and_extract
    so the threshold logic can be unit tested without a database or a mocked
    Gemini call — this is the single most business-critical rule in the
    whole pipeline (it's what decides whether a human ever looks at the
    output), so it earns its own tested, named function rather than living
    as an inline ternary.
    """
    if extraction_confidence < CONFIDENCE_THRESHOLD or classification_confidence < CONFIDENCE_THRESHOLD:
        return "needs_review"
    return "auto_approved"


class ClassificationService:
    def __init__(self, db: Session):
        self.db = db
        self.document_repo = DocumentRepository(db)
        self.extraction_repo = ExtractionRepository(db)

    def classify_and_extract(self, document: Document) -> None:
        if not document.ocr_text or not document.ocr_text.strip():
            self.document_repo.update_status(
                document, "failed", error_message="No text could be extracted from this document."
            )
            return

        classification = classify_document(document.ocr_text)
        category = self.db.query(Category).filter_by(name=classification.category).first()
        if category:
            self.document_repo.set_category(document, category.id)

        extraction = extract_fields(document.ocr_text, classification.category)

        review_status = determine_review_status(extraction.confidence, classification.confidence)

        self.extraction_repo.create(
            document_id=document.id,
            extracted_fields=extraction.extracted_fields,
            confidence_score=min(extraction.confidence, classification.confidence),
            summary=extraction.summary,
            key_points=extraction.key_points,
            risk_flags=extraction.risk_flags,
            suggested_tags=extraction.suggested_tags,
            review_status=review_status,
        )

        final_status = "needs_review" if review_status == "needs_review" else "completed"
        self.document_repo.update_status(document, final_status)

        logger.info(
            "document.classified_and_extracted",
            extra={
                "document_id": str(document.id),
                "category": classification.category,
                "confidence": extraction.confidence,
                "review_status": review_status,
            },
        )
