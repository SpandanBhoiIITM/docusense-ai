import uuid
from pydantic import BaseModel


class SearchResultItem(BaseModel):
    document_id: uuid.UUID
    original_filename: str
    category_id: int | None
    status: str
    summary: str | None
    relevance_score: float | None = None  # populated for semantic search only


class SearchResponse(BaseModel):
    query: str
    mode: str  # "fulltext" | "semantic"
    total: int
    results: list[SearchResultItem]
