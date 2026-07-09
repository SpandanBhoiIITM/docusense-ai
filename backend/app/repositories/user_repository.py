import uuid
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.models.user import User, Role, RefreshToken


class UserRepository:
    """
    Repository layer: ONLY database queries. No password hashing, no token
    creation, no validation — that all belongs in AuthService. This
    boundary is what lets us swap SQLAlchemy for something else later
    (or mock this class entirely) without touching business logic.
    """

    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str) -> User | None:
        stmt = select(User).options(joinedload(User.role)).where(User.email == email)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_by_id(self, user_id: uuid.UUID) -> User | None:
        stmt = select(User).options(joinedload(User.role)).where(User.id == user_id)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_role_by_name(self, name: str) -> Role | None:
        stmt = select(Role).where(Role.name == name)
        return self.db.execute(stmt).scalar_one_or_none()

    def create_user(self, *, email: str, hashed_password: str, full_name: str, role_id: int) -> User:
        user = User(
            email=email,
            hashed_password=hashed_password,
            full_name=full_name,
            role_id=role_id,
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def update_password(self, user: User, hashed_password: str) -> None:
        user.hashed_password = hashed_password
        self.db.commit()

    def mark_email_verified(self, user: User) -> None:
        user.is_email_verified = True
        self.db.commit()

    # --- Refresh tokens ---

    def store_refresh_token(self, *, user_id: uuid.UUID, token_hash: str, expires_at: datetime) -> RefreshToken:
        record = RefreshToken(user_id=user_id, token_hash=token_hash, expires_at=expires_at)
        self.db.add(record)
        self.db.commit()
        return record

    def get_valid_refresh_token(self, token_hash: str) -> RefreshToken | None:
        stmt = select(RefreshToken).where(
            RefreshToken.token_hash == token_hash,
            RefreshToken.revoked.is_(False),
        )
        record = self.db.execute(stmt).scalar_one_or_none()
        if record and record.expires_at.replace(tzinfo=timezone.utc) < datetime.now(timezone.utc):
            return None
        return record

    def revoke_refresh_token(self, token_hash: str) -> None:
        record = self.db.execute(
            select(RefreshToken).where(RefreshToken.token_hash == token_hash)
        ).scalar_one_or_none()
        if record:
            record.revoked = True
            self.db.commit()
