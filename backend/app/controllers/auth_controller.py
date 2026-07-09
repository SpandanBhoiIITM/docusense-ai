from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.services.auth_service import (
    AuthService,
    InvalidCredentialsError,
    EmailAlreadyExistsError,
    InvalidTokenError,
)
from app.schemas.auth_schema import SignupRequest, LoginRequest, RefreshRequest, TokenResponse, UserResponse


class AuthController:
    """
    Translates between HTTP concerns (status codes, HTTPException) and the
    service layer (which raises plain Python exceptions). This is the ONLY
    layer that should import HTTPException — keeping services HTTP-agnostic
    means they're reusable from Celery workers, CLI scripts, or a future
    GraphQL layer without modification.
    """

    def __init__(self, db: Session):
        self.service = AuthService(db)

    def signup(self, payload: SignupRequest) -> UserResponse:
        try:
            user = self.service.signup(payload)
        except EmailAlreadyExistsError as exc:
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc))
        return UserResponse(
            id=user.id, email=user.email, full_name=user.full_name,
            role=user.role.name, is_active=user.is_active, is_email_verified=user.is_email_verified,
        )

    def login(self, payload: LoginRequest) -> TokenResponse:
        try:
            return self.service.login(payload.email, payload.password)
        except InvalidCredentialsError as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))

    def refresh(self, payload: RefreshRequest) -> TokenResponse:
        try:
            return self.service.refresh(payload.refresh_token)
        except InvalidTokenError as exc:
            raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))

    def logout(self, payload: RefreshRequest) -> None:
        self.service.logout(payload.refresh_token)
