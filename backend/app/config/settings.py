"""
Centralized application settings.

Why Pydantic BaseSettings instead of os.getenv() scattered everywhere:
- Fails fast at startup if a required env var is missing, instead of failing
  at 2am in production when that code path finally runs.
- Gives us type validation for free (e.g. ACCESS_TOKEN_EXPIRE_MINUTES must be int).
- Single source of truth — every module imports `settings` instead of reading
  the environment directly, which makes testing (overriding settings) trivial.
"""
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # --- App ---
    APP_NAME: str = "DocuSense AI"
    ENVIRONMENT: str = "development"  # development | staging | production
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # --- Database ---
    DATABASE_URL: str  # postgresql+psycopg://user:pass@host:port/dbname

    # --- Redis / Celery ---
    REDIS_URL: str  # redis://default:password@host:port
    CELERY_BROKER_URL: str | None = None
    CELERY_RESULT_BACKEND: str | None = None

    # --- Auth / JWT ---
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # --- AWS S3 ---
    AWS_ACCESS_KEY_ID: str = ""
    AWS_SECRET_ACCESS_KEY: str = ""
    AWS_REGION: str = "ap-south-1"
    S3_BUCKET_NAME: str = "docusense-ai-documents"
    # Set this to use an S3-compatible service instead of real AWS — e.g.
    # http://minio:9000 for local Docker testing with MinIO. Leave empty to
    # use real AWS S3. This is what lets local development work with zero
    # AWS account/card required, while production still talks to real S3
    # unchanged (see s3_client.py).
    AWS_ENDPOINT_URL: str = ""
    S3_FORCE_PATH_STYLE: bool = False
    # Presigned URLs are opened by the user's BROWSER, not the backend
    # container — so if AWS_ENDPOINT_URL is an internal Docker hostname
    # (e.g. http://minio:9000, resolvable only inside the Docker network),
    # presigned URLs must instead point at a browser-reachable address (e.g.
    # http://localhost:9000). Falls back to AWS_ENDPOINT_URL if unset, which
    # is correct for real AWS S3 (same public URL either way).
    AWS_PUBLIC_ENDPOINT_URL: str = ""

    # --- AI / Gemini ---
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"  # stable; swap to a "-preview" model at your own risk in prod

    # --- CORS ---
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000"]

    # --- Rate limiting ---
    RATE_LIMIT_PER_MINUTE: int = 60

    # --- Email (for verification / password reset) ---
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    EMAIL_FROM: str = "no-reply@docusense.ai"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @property
    def celery_broker(self) -> str:
        return self.CELERY_BROKER_URL or self.REDIS_URL

    @property
    def celery_backend(self) -> str:
        return self.CELERY_RESULT_BACKEND or self.REDIS_URL


@lru_cache
def get_settings() -> Settings:
    """
    Cached so we parse env vars once per process, not on every import.
    Tests can override via `get_settings.cache_clear()` + monkeypatched env.
    """
    return Settings()


settings = get_settings()
