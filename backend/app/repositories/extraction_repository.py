import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.extraction import Extraction


class ExtractionRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, *, document_id: uuid.UUID, extracted_fields: dict, confidence_score: float,
               summary: str, key_points: list, risk_flags: list, suggested_tags: list,
               review_status: str) -> Extraction:
        record = Extraction(
            document_id=document_id,
            extracted_fields=extracted_fields,
            confidence_score=confidence_score,
            summary=summary,
            key_points=key_points,
            risk_flags=risk_flags,
            suggested_tags=suggested_tags,
            review_status=review_status,
        )
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def get_by_document_id(self, document_id: uuid.UUID) -> Extraction | None:
        stmt = select(Extraction).where(Extraction.document_id == document_id).order_by(
            Extraction.created_at.desc()
        )
        return self.db.execute(stmt).scalars().first()

    def list_needs_review(self, page: int, page_size: int) -> tuple[list[Extraction], int]:
        stmt = select(Extraction).where(Extraction.review_status == "needs_review")
        total = len(self.db.execute(stmt).scalars().all())
        stmt = stmt.order_by(Extraction.created_at.asc()).offset((page - 1) * page_size).limit(page_size)
        return list(self.db.execute(stmt).scalars().all()), total

    def set_review_decision(self, extraction: Extraction, *, reviewer_id: uuid.UUID, approved: bool) -> None:
        extraction.review_status = "approved" if approved else "rejected"
        extraction.reviewed_by = reviewer_id
        self.db.commit()

    def set_embedding_vector_id(self, extraction: Extraction, vector_id: str) -> None:
        extraction.embedding_vector_id = vector_id
        self.db.commit()
