import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User, Role
from app.repositories.user_repository import UserRepository
from app.repositories.extraction_repository import ExtractionRepository
from app.repositories.audit_repository import AuditRepository


class AdminService:
    def __init__(self, db: Session):
        self.db = db
        self.user_repo = UserRepository(db)
        self.extraction_repo = ExtractionRepository(db)
        self.audit_repo = AuditRepository(db)

    def list_users(self, page: int, page_size: int) -> tuple[list[User], int]:
        stmt = select(User).order_by(User.created_at.desc())
        total = len(self.db.execute(stmt).scalars().all())
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)
        return list(self.db.execute(stmt).scalars().all()), total

    def update_user_role(self, *, admin_id: uuid.UUID, target_user_id: uuid.UUID, new_role_name: str) -> User:
        user = self.user_repo.get_by_id(target_user_id)
        if user is None:
            raise ValueError("User not found")
        role = self.user_repo.get_role_by_name(new_role_name)
        if role is None:
            raise ValueError(f"Role '{new_role_name}' does not exist")

        old_role = user.role.name
        user.role_id = role.id
        self.db.commit()

        self.audit_repo.log(
            user_id=admin_id, action="user.role_change", entity_type="user", entity_id=target_user_id,
            metadata={"old_role": old_role, "new_role": new_role_name},
        )
        return user

    def update_user_status(self, *, admin_id: uuid.UUID, target_user_id: uuid.UUID, is_active: bool) -> User:
        user = self.user_repo.get_by_id(target_user_id)
        if user is None:
            raise ValueError("User not found")

        user.is_active = is_active
        self.db.commit()

        self.audit_repo.log(
            user_id=admin_id, action="user.status_change", entity_type="user", entity_id=target_user_id,
            metadata={"is_active": is_active},
        )
        return user

    def get_review_queue(self, page: int, page_size: int):
        return self.extraction_repo.list_needs_review(page, page_size)

    def submit_review_decision(self, *, extraction_id: uuid.UUID, reviewer_id: uuid.UUID, approved: bool) -> None:
        from app.models.extraction import Extraction
        extraction = self.db.execute(
            select(Extraction).where(Extraction.id == extraction_id)
        ).scalar_one_or_none()
        if extraction is None:
            raise ValueError("Extraction not found")

        self.extraction_repo.set_review_decision(extraction, reviewer_id=reviewer_id, approved=approved)

        self.audit_repo.log(
            user_id=reviewer_id, action="extraction.review_decision", entity_type="extraction",
            entity_id=extraction_id, metadata={"approved": approved},
        )

    def list_audit_logs(self, page: int, page_size: int):
        return self.audit_repo.list_logs(page, page_size)
