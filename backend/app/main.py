from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette.exceptions import HTTPException as StarletteHTTPException

from app.config.settings import settings
from app.config.logging_config import configure_logging
from app.api.v1.router import api_router
from app.middlewares.error_handler import unhandled_exception_handler, http_exception_handler
from app.middlewares.rate_limiter import RateLimitMiddleware

configure_logging()


def create_app() -> FastAPI:
    """
    Application factory pattern instead of a bare module-level `app = FastAPI()`.
    This makes it possible to create multiple app instances with different
    settings for testing (e.g. a test app pointed at a test database) without
    import-time side effects.
    """
    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        description="Enterprise Document Intelligence Platform — OCR + LLM powered "
                     "document classification, extraction, and semantic search.",
        docs_url="/docs" if settings.ENVIRONMENT != "production" else None,
        redoc_url="/redoc" if settings.ENVIRONMENT != "production" else None,
    )

    # CORS: explicit allow-list from settings, never "*" with credentials — that
    # combination is a documented CORS misconfiguration that defeats the point
    # of CORS entirely.
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.ALLOWED_ORIGINS,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
        allow_headers=["Authorization", "Content-Type"],
    )

    app.add_middleware(RateLimitMiddleware)

    app.add_exception_handler(StarletteHTTPException, http_exception_handler)
    app.add_exception_handler(Exception, unhandled_exception_handler)

    app.include_router(api_router, prefix=settings.API_V1_PREFIX)

    @app.get("/health", tags=["Health"])
    def health_check():
        # Deliberately no DB/Redis ping here — this endpoint is what Railway/
        # Render hit every few seconds for liveness. A DB-dependent health
        # check means a brief DB blip takes the whole service out of rotation.
        # Deeper dependency checks belong in a separate /health/ready endpoint.
        return {"status": "ok", "service": settings.APP_NAME}

    return app


app = create_app()
