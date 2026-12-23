"""OG UTILITIES FastAPI application entry point."""

import json
import logging
import time
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError

from backend.config import get_settings
from backend.core.logging_config import setup_logging
from backend.database import check_db_connection, init_db
from backend.routers.auth_router import router as auth_router
from backend.routers.plan_router import router as plan_router

settings = get_settings()
setup_logging(settings.log_level)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize database schema on application startup."""
    try:
        init_db()
    except Exception as exc:
        logger.error(
            "Database initialization deferred or failed (%s). Verify MySQL connection settings.",
            type(exc).__name__,
        )
    yield


app = FastAPI(
    title=f"{settings.app_name} API",
    description="Enterprise Electricity & Natural Gas Distribution Management Portal REST API",
    version=settings.app_version,
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def _mask_token(token: str) -> str:
    """Return a safe masked preview of a JWT token for logs."""
    if len(token) <= 20:
        return "***"
    return f"{token[:12]}...{token[-8:]}"


@app.middleware("http")
async def log_requests_and_responses(request: Request, call_next):
    """Log FastAPI endpoints, sanitized response summaries, and masked JWT status."""
    start = time.perf_counter()
    auth_header = request.headers.get("authorization", "")
    if auth_header.lower().startswith("bearer "):
        token_preview = f"Bearer {_mask_token(auth_header[7:].strip())}"
    else:
        token_preview = "None"

    logger.info("--> %s %s | auth=%s", request.method, request.url.path, token_preview)

    response = await call_next(request)
    elapsed_ms = (time.perf_counter() - start) * 1000

    # Read and sanitize JSON response body for API endpoints (skipping Swagger static/openapi)
    if request.url.path.startswith("/api/") or request.url.path == "/health":
        body_bytes = b""
        async for chunk in response.body_iterator:
            body_bytes += chunk

        summary = body_bytes.decode("utf-8", errors="replace")
        try:
            parsed = json.loads(summary)
            if isinstance(parsed, dict) and isinstance(parsed.get("data"), dict):
                data_copy = dict(parsed["data"])
                if "access_token" in data_copy and isinstance(data_copy["access_token"], str):
                    data_copy["access_token"] = _mask_token(data_copy["access_token"])
                parsed["data"] = data_copy
                summary = json.dumps(parsed)
        except ValueError:
            pass

        logger.info(
            "<-- %s %s | status=%s | time=%.1fms | response=%s",
            request.method,
            request.url.path,
            response.status_code,
            elapsed_ms,
            summary,
        )

        from starlette.responses import Response

        headers = dict(response.headers)
        headers.pop("content-length", None)
        return Response(
            content=body_bytes,
            status_code=response.status_code,
            headers=headers,
            media_type=response.media_type,
        )

    logger.info(
        "<-- %s %s | status=%s | time=%.1fms",
        request.method,
        request.url.path,
        response.status_code,
        elapsed_ms,
    )
    return response


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException) -> JSONResponse:
    """Return consistent JSON error payload for HTTP exceptions."""
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "message": exc.detail,
        },
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Return user-friendly validation errors without internal stack traces."""
    errors = []
    for err in exc.errors():
        field = ".".join(str(loc) for loc in err.get("loc", []) if loc != "body")
        msg = err.get("msg", "Invalid value")
        # Strip Pydantic's "Value error, " prefix for cleaner UI messages
        if msg.startswith("Value error, "):
            msg = msg.removeprefix("Value error, ")
        errors.append({"field": field, "message": msg})

    first_message = errors[0]["message"] if errors else "Invalid request payload."
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "success": False,
            "message": first_message,
            "errors": errors,
        },
    )


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(
    request: Request, exc: SQLAlchemyError
) -> JSONResponse:
    """Handle unexpected database errors safely without exposing DB details."""
    logger.error("Unhandled SQLAlchemy error on %s: %s", request.url.path, type(exc).__name__)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": "A database service error occurred. Please try again later.",
        },
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Catch-all handler to prevent raw exception leakage."""
    logger.error("Unhandled server error on %s: %s", request.url.path, type(exc).__name__)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "success": False,
            "message": "An unexpected internal error occurred. Please try again later.",
        },
    )


app.include_router(auth_router)
app.include_router(plan_router)


@app.get("/health", tags=["System"], summary="API and database health check")
def health_check() -> dict:
    """Return service health status."""
    db_ok = check_db_connection()
    return {
        "success": True,
        "service": settings.app_name,
        "version": settings.app_version,
        "database_connected": db_ok,
    }
