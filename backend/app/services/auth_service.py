import hashlib
import logging
import uuid

from sqlalchemy.orm import Session

from app.repositories.user_repository import UserRepository
from app.utils.security import (
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token,
    TokenPayloadInvalid,
)
from app.schemas.auth_schema import SignupRequest, TokenResponse

logger = logging.getLogger(__name__)


class AuthError(Exception):
    """Base class for expected auth failures -> mapped to HTTP responses in the controller."""


class InvalidCredentialsError(AuthError):
    pass


class EmailAlreadyExistsError(AuthError):
    pass


class InvalidTokenError(AuthError):
    pass


def _hash_token(token: str) -> str:
    # We never store raw refresh tokens — if the DB leaks, stored hashes are
    # useless to an attacker without also having the JWT secret. Cheap and
    # meaningfully raises the bar; SHA-256 is fine here since the token
    # itself is already high-entropy (unlike a user password).
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


class AuthService:
    DEFAULT_ROLE = "analyst"  # least-privilege default; admins are promoted manually

    def __init__(self, db: Session):
        self.db = db
        self.repo = UserRepository(db)

    def signup(self, payload: SignupRequest):
        if self.repo.get_by_email(payload.email):
            raise EmailAlreadyExistsError("An account with this email already exists")

        role = self.repo.get_role_by_name(self.DEFAULT_ROLE)
        if role is None:
            # Defensive: roles table must be seeded via migration/seed script.
            raise RuntimeError(
                f"Default role '{self.DEFAULT_ROLE}' not found — run db seed script"
            )

        user = self.repo.create_user(
            email=payload.email,
            hashed_password=hash_password(payload.password),
            full_name=payload.full_name,
            role_id=role.id,
        )
        logger.info("user.signup", extra={"user_id": str(user.id)})
        # NOTE: email verification token generation + send is wired in the
        # notification_service (Phase 2B) — kept out of this method to avoid
        # auth_service depending on SMTP/email concerns (single responsibility).
        return user

    def login(self, email: str, password: str) -> TokenResponse:
        user = self.repo.get_by_email(email)
        if not user or not verify_password(password, user.hashed_password):
            raise InvalidCredentialsError("Incorrect email or password")
        if not user.is_active:
            raise InvalidCredentialsError("Account is deactivated")

        return self._issue_tokens(user.id, user.role.name)

    def refresh(self, refresh_token: str) -> TokenResponse:
        try:
            payload = decode_token(refresh_token)
        except TokenPayloadInvalid as exc:
            raise InvalidTokenError("Refresh token is invalid or expired") from exc

        if payload.get("type") != "refresh":
            raise InvalidTokenError("Provided token is not a refresh token")

        token_hash = _hash_token(refresh_token)
        stored = self.repo.get_valid_refresh_token(token_hash)
        if stored is None:
            raise InvalidTokenError("Refresh token has been revoked or expired")

        user = self.repo.get_by_id(uuid.UUID(payload["sub"]))
        if user is None or not user.is_active:
            raise InvalidTokenError("User no longer active")

        # Rotate: revoke the used refresh token and issue a brand new pair.
        # Refresh token rotation limits the blast radius if a token is stolen —
        # it can only be replayed once before detection (reuse of a revoked
        # token is a strong signal of theft, worth alerting on in production).
        self.repo.revoke_refresh_token(token_hash)
        return self._issue_tokens(user.id, user.role.name)

    def logout(self, refresh_token: str) -> None:
        self.repo.revoke_refresh_token(_hash_token(refresh_token))

    def _issue_tokens(self, user_id: uuid.UUID, role_name: str) -> TokenResponse:
        access_token = create_access_token(user_id, role_name)
        refresh_token, expires_at = create_refresh_token(user_id)
        self.repo.store_refresh_token(
            user_id=user_id, token_hash=_hash_token(refresh_token), expires_at=expires_at
        )
        return TokenResponse(access_token=access_token, refresh_token=refresh_token)
