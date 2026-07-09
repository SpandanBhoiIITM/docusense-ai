import uuid

from fastapi import APIRouter, Depends, UploadFile, File, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.controllers.document_controller import DocumentController
from app.middlewares.auth_middleware import get_current_user
from app.middlewares.rbac_middleware import require_roles
from app.schemas.document_schema import DocumentUploadResponse, DocumentDetailResponse, DocumentListResponse
from app.models.user import User

router = APIRouter(prefix="/documents", tags=["Documents"])


@router.post("/upload", response_model=DocumentUploadResponse, status_code=201)
def upload_document(
    file: UploadFile = File(...),
    # Viewers are read-only per the RBAC matrix — upload requires at least analyst.
    current_user: User = Depends(require_roles("admin", "manager", "analyst")),
    db: Session = Depends(get_db),
):
    return DocumentController(db).upload(file, current_user)


@router.get("", response_model=DocumentListResponse)
def list_documents(
    status_filter: str | None = Query(None, alias="status"),
    category_id: int | None = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return DocumentController(db).list(current_user, status_filter, category_id, page, page_size)


@router.get("/{document_id}", response_model=DocumentDetailResponse)
def get_document(
    document_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return DocumentController(db).get(document_id, current_user)
