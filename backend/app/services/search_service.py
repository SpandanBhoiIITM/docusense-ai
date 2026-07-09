import uuid

from sqlalchemy import select, or_, func
from sqlalchemy.orm import Session

from app.models.document import Document
from app.models.extraction import Extraction
from app.schemas.search_schema import SearchResultItem


class SearchService:
    def __init__(self, db: Session):
        self.db = db

    def fulltext_search(self, *, query: str, requester_id: uuid.UUID, requester_role: str,
                         limit: int = 20) -> list[SearchResultItem]:
        """
        Uses Postgres ILIKE across filename + OCR text + extraction summary.
        This is deliberately NOT Postgres full-text search (tsvector/GIN) for
        the MVP — ILIKE is simple, correct, and fast enough at MVP data
        volumes. tsvector is the documented upgrade path once document count
        grows past what a sequential ILIKE scan handles comfortably (a GIN
        index migration, not a rewrite).
        """
        pattern = f"%{query}%"
        stmt = (
            select(Document, Extraction.summary)
            .outerjoin(Extraction, Extraction.document_id == Document.id)
            .where(
                or_(
                    Document.original_filename.ilike(pattern),
                    Document.ocr_text.ilike(pattern),
                    Extraction.summary.ilike(pattern),
                )
            )
        )
        if requester_role not in ("admin", "manager"):
            stmt = stmt.where(Document.uploaded_by == requester_id)

        stmt = stmt.limit(limit)
        rows = self.db.execute(stmt).all()

        return [
            SearchResultItem(
                document_id=doc.id, original_filename=doc.original_filename,
                category_id=doc.category_id, status=doc.status, summary=summary,
            )
            for doc, summary in rows
        ]

    def semantic_search(self, *, query: str, requester_id: uuid.UUID, requester_role: str,
                         limit: int = 10) -> list[SearchResultItem]:
        """
        Embeds the query, searches FAISS for nearest extraction vectors, then
        loads the corresponding documents from Postgres and re-applies
        ownership scoping — FAISS has no concept of RBAC, so the access check
        MUST happen after retrieval, never skipped just because a vector
        search doesn't route through the usual repository filters.
        """
        from app.ai.embeddings import embed_text
        from app.ai.vector_store import vector_store

        query_vector = embed_text(query)
        raw_hits = vector_store.search(query_vector, top_k=limit * 2)  # over-fetch, then filter by access
        if not raw_hits:
            return []

        extraction_ids = [uuid.UUID(eid) for eid, _ in raw_hits]
        score_by_id = {eid: score for eid, score in raw_hits}

        stmt = (
            select(Extraction, Document)
            .join(Document, Document.id == Extraction.document_id)
            .where(Extraction.id.in_(extraction_ids))
        )
        if requester_role not in ("admin", "manager"):
            stmt = stmt.where(Document.uploaded_by == requester_id)

        rows = self.db.execute(stmt).all()

        results = [
            SearchResultItem(
                document_id=doc.id, original_filename=doc.original_filename,
                category_id=doc.category_id, status=doc.status, summary=extraction.summary,
                relevance_score=score_by_id.get(str(extraction.id)),
            )
            for extraction, doc in rows
        ]
        results.sort(key=lambda r: r.relevance_score or 0, reverse=True)
        return results[:limit]
