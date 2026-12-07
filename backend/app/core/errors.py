import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)


GENERIC_SERVER_ERROR_MESSAGE = "An internal error occurred. Please try again later."


def _server_error_response() -> JSONResponse:
    """Uniform 500 envelope that never exposes internal exception details (NFR-14)."""
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "error": {"code": 500, "message": GENERIC_SERVER_ERROR_MESSAGE},
        },
    )


def _log_http_error(request: Request, exc: StarletteHTTPException) -> None:
    """Log HTTP errors at a severity matching their status class."""
    if exc.status_code >= 500:
        logger.error(
            "Internal server error (%s) on %s %s: %s",
            exc.status_code,
            request.method,
            request.url.path,
            exc.detail,
        )
    elif exc.status_code in (status.HTTP_401_UNAUTHORIZED, status.HTTP_403_FORBIDDEN):
        logger.warning(
            "Security rejection (%s) on %s %s: %s",
            exc.status_code,
            request.method,
            request.url.path,
            exc.detail,
        )
    elif exc.status_code >= 400:
        logger.info(
            "Client error (%s) on %s %s: %s",
            exc.status_code,
            request.method,
            request.url.path,
            exc.detail,
        )


def setup_exception_handlers(app: FastAPI) -> None:
    """Register standard application exception handlers."""

    @app.exception_handler(SQLAlchemyError)
    async def database_exception_handler(request: Request, exc: SQLAlchemyError):
        # Database failures (e.g. SQLite "database is locked") outside a service-level
        # transaction handler must still return the JSON envelope, not plain text.
        logger.error(
            "Database error on %s %s: %s", request.method, request.url.path, exc.__class__.__name__
        )
        return _server_error_response()

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        logger.exception("Unhandled error on %s %s", request.method, request.url.path)
        return _server_error_response()

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        _log_http_error(request, exc)

        return JSONResponse(
            status_code=exc.status_code,
            content={
                "success": False,
                "error": {
                    "code": exc.status_code,
                    "message": exc.detail,
                },
            },
        )

    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):
        # Normalize error objects (e.g. ValueError in ctx) to JSON-serializable primitives
        safe_errors = []
        for err in exc.errors():
            item = {}
            for k, v in err.items():
                if k == "ctx" and isinstance(v, dict):
                    item[k] = {ctx_k: str(ctx_v) for ctx_k, ctx_v in v.items()}
                else:
                    item[k] = v
            safe_errors.append(item)

        logger.warning(
            "Validation failure on %s %s: %d error(s)",
            request.method,
            request.url.path,
            len(safe_errors),
        )

        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={
                "success": False,
                "error": {
                    "code": 422,
                    "message": "Validation error in request parameters",
                    "details": safe_errors,
                },
            },
        )
