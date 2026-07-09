import uuid

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.middlewares.rbac_middleware import require_roles
from app.services.admin_service import AdminService
from app.schemas.admin_schema import (
    AdminUserResponse, UpdateUserRoleRequest, UpdateUserStatusRequest,
    AuditLogListResponse, AuditLogResponse, ReviewQueueResponse, ReviewQueueItem, ReviewDecisionRequest,
)
from app.models.user import User

router = APIRouter(prefix="/admin", tags=["Admin"])


# --- User management (admin only — see RBAC matrix in Phase 1 docs) ---

@router.get("/users", response_model=list[AdminUserResponse])
def list_users(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    users, _ = AdminService(db).list_users(page, page_size)
    return [AdminUserResponse.model_validate(u) for u in users]


@router.patch("/users/{user_id}/role", response_model=AdminUserResponse)
def update_user_role(
    user_id: uuid.UUID, payload: UpdateUserRoleRequest,
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    try:
        user = AdminService(db).update_user_role(admin_id=current_user.id, target_user_id=user_id,
                                                   new_role_name=payload.role)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return AdminUserResponse.model_validate(user)


@router.patch("/users/{user_id}/status", response_model=AdminUserResponse)
def update_user_status(
    user_id: uuid.UUID, payload: UpdateUserStatusRequest,
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    try:
        user = AdminService(db).update_user_status(admin_id=current_user.id, target_user_id=user_id,
                                                     is_active=payload.is_active)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))
    return AdminUserResponse.model_validate(user)


# --- Manual review queue (admin + manager, per RBAC matrix) ---

@router.get("/review-queue", response_model=ReviewQueueResponse)
def get_review_queue(
    page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(require_roles("admin", "manager")),
    db: Session = Depends(get_db),
):
    items, total = AdminService(db).get_review_queue(page, page_size)
    return ReviewQueueResponse(
        total=total, page=page, page_size=page_size,
        items=[
            ReviewQueueItem(
                extraction_id=e.id, document_id=e.document_id,
                original_filename=e.document.original_filename,
                confidence_score=float(e.confidence_score) if e.confidence_score is not None else None,
                extracted_fields=e.extracted_fields, summary=e.summary,
            )
            for e in items
        ],
    )


@router.post("/review-queue/{extraction_id}/decision", status_code=status.HTTP_204_NO_CONTENT)
def submit_review_decision(
    extraction_id: uuid.UUID, payload: ReviewDecisionRequest,
    current_user: User = Depends(require_roles("admin", "manager")),
    db: Session = Depends(get_db),
):
    try:
        AdminService(db).submit_review_decision(
            extraction_id=extraction_id, reviewer_id=current_user.id, approved=payload.approved,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc))


# --- Audit logs (admin only) ---

@router.get("/audit-logs", response_model=AuditLogListResponse)
def list_audit_logs(
    page: int = Query(1, ge=1), page_size: int = Query(50, ge=1, le=200),
    current_user: User = Depends(require_roles("admin")),
    db: Session = Depends(get_db),
):
    logs, total = AdminService(db).list_audit_logs(page, page_size)
    return AuditLogListResponse(
        total=total, page=page, page_size=page_size,
        items=[AuditLogResponse.model_validate(l) for l in logs],
    )
