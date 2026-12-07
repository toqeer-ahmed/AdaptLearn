import logging

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

logger = logging.getLogger(__name__)


def setup_exception_handlers(app: FastAPI) -> None:
    """Register standard application exception handlers."""

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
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
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                "success": False,
                "error": {
                    "code": 422,
                    "message": "Validation error in request parameters",
                    "details": safe_errors,
                },
            },
        )

