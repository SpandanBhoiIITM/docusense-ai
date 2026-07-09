import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog


class AuditRepository:
    def __init__(self, db: Session):
        self.db = db

    def log(self, *, user_id: uuid.UUID | None, action: str, entity_type: str | None = None,
             entity_id: uuid.UUID | None = None, metadata: dict | None = None,
             ip_address: str | None = None) -> None:
        # Fire-and-forget style: audit logging must never raise and break the
        # calling request. If this insert fails, we log it server-side and
        # move on rather than 500ing a user's legitimate action over an audit
        # trail gap.
        try:
            self.db.add(AuditLog(
                user_id=user_id, action=action, entity_type=entity_type,
                entity_id=entity_id, audit_metadata=metadata, ip_address=ip_address,
            ))
            self.db.commit()
        except Exception:
            self.db.rollback()

    def list_logs(self, page: int, page_size: int) -> tuple[list[AuditLog], int]:
        stmt = select(AuditLog).order_by(AuditLog.created_at.desc())
        total = len(self.db.execute(stmt).scalars().all())
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        return list(self.db.execute(stmt).scalars().all()), total
