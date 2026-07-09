import uuid
from datetime import datetime
from pydantic import BaseModel


class DocumentResponse(BaseModel):
    id: uuid.UUID
    original_filename: str
    file_type: str
    file_size_bytes: int | None
    status: str
    category_id: int | None
    detected_language: str | None
    error_message: str | None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DocumentUploadResponse(BaseModel):
    id: uuid.UUID
    original_filename: str
    status: str
    message: str = "Document uploaded and queued for processing."


class DocumentListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[DocumentResponse]


class DocumentDetailResponse(DocumentResponse):
    ocr_text_preview: str | None = None  # truncated — full text via a dedicated endpoint if needed
    download_url: str | None = None
