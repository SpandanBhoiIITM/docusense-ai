import logging
import uuid

from fastapi import Request, status
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)


async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    Catches anything not already turned into an HTTPException.

    We deliberately never leak str(exc) to the client for unhandled errors —
    stack traces/DB errors can reveal schema details, file paths, or internal
    hostnames. We log the full detail server-side keyed by an error_id, and
    return only that id to the client so it can be correlated with logs when
    the user reports "something broke".
    """
    error_id = str(uuid.uuid4())
    logger.error(
        "unhandled_exception",
        extra={"error_id": error_id, "path": str(request.url)},
        exc_info=exc,
    )
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "detail": "An unexpected error occurred. Please try again or contact support.",
            "error_id": error_id,
        },
    )


async def http_exception_handler(request: Request, exc: StarletteHTTPException) -> JSONResponse:
    return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})
