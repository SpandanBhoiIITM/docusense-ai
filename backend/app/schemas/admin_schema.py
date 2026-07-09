import uuid
from datetime import datetime
from pydantic import BaseModel


class AdminUserResponse(BaseModel):
    id: uuid.UUID
    email: str
    full_name: str
    role: str
    is_active: bool
    is_email_verified: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UpdateUserRoleRequest(BaseModel):
    role: str  # admin | manager | analyst | viewer


class UpdateUserStatusRequest(BaseModel):
    is_active: bool


class AuditLogResponse(BaseModel):
    id: uuid.UUID
    user_id: uuid.UUID | None
    action: str
    entity_type: str | None
    entity_id: uuid.UUID | None
    ip_address: str | None
    created_at: datetime

    model_config = {"from_attributes": True}


class AuditLogListResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[AuditLogResponse]


class ReviewQueueItem(BaseModel):
    extraction_id: uuid.UUID
    document_id: uuid.UUID
    original_filename: str
    confidence_score: float | None
    extracted_fields: dict
    summary: str | None

    model_config = {"from_attributes": True}


class ReviewQueueResponse(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[ReviewQueueItem]


class ReviewDecisionRequest(BaseModel):
    approved: bool
