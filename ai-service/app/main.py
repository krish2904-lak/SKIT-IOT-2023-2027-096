"""
FastAPI Application Entrypoint for F-096 Backend & AI Recommendation Service.
Assembles modular routes, relational SQLite persistence, authentication,
college ERP integration, TreeSHAP explainability, TF-IDF similarity, and resume extraction.
"""

from contextlib import asynccontextmanager
import sys
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

# Ensure repository root is on sys.path so 'model' package is always resolvable
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app.core.config import settings
from app.core.logging import logger
from app.db import init_db
from app.routes import (
    auth,
    erp,
    explainability,
    profiles,
    recommendations,
    resume,
    system,
)
from model.explainability import ShapExplainer
from model.recommendation.analyzer import StackSimilarityScorer
from model.recommendation.predictor import TechStackPredictor

_STATUS_ERROR_CODES = {
    400: "BAD_REQUEST",
    401: "UNAUTHORIZED",
    403: "FORBIDDEN",
    404: "NOT_FOUND",
    409: "CONFLICT",
    413: "FILE_TOO_LARGE",
    415: "UNSUPPORTED_MEDIA_TYPE",
    422: "VALIDATION_ERROR",
    500: "INTERNAL_ERROR",
    503: "SERVICE_UNAVAILABLE",
}


def _build_error_payload(status_code: int, detail: object, message: str | None = None) -> dict:
    code = _STATUS_ERROR_CODES.get(status_code, "HTTP_ERROR")
    msg = message if message is not None else (detail if isinstance(detail, str) else "Request validation failed.")
    return {
        "detail": detail,
        "error": {
            "code": code,
            "message": msg,
            "status": status_code,
        },
    }


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initializes relational database schema and warms up ML/SHAP singletons once at startup."""
    init_db()
    try:
        TechStackPredictor.get_instance()
        ShapExplainer.get_instance()
        StackSimilarityScorer.get_instance()
    except Exception as e:
        logger.warning("Startup warm-up note: %s", type(e).__name__)
    yield


app = FastAPI(
    title=settings.app_name,
    description=(
        "Personalized AI Technology Stack Recommendation & Student Backend Service with "
        "SQLite Relational Persistence, JWT Authentication, College ERP Adapter, "
        "TreeSHAP Explainability, TF-IDF Similarity, and Resume Extraction."
    ),
    version=settings.version,
    lifespan=lifespan,
)

# Ensure database schema exists even when TestClient is constructed without lifespan context
init_db()

allow_all_origins = settings.cors_origins == ["*"]
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=not allow_all_origins,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)


@app.middleware("http")
async def enforce_request_size_limit(request: Request, call_next):
    """Rejects requests whose Content-Length exceeds configured maximum body bytes (6 MB)."""
    content_length = request.headers.get("content-length")
    if content_length is not None:
        try:
            if int(content_length) > settings.max_request_body_bytes:
                max_mb = round(settings.max_request_body_bytes / (1024 * 1024), 2)
                msg = f"Request payload exceeds maximum allowed limit of {max_mb} MB."
                return JSONResponse(
                    status_code=status.HTTP_413_CONTENT_TOO_LARGE,
                    content=_build_error_payload(status.HTTP_413_CONTENT_TOO_LARGE, msg, msg),
                )
        except ValueError:
            msg = "Invalid Content-Length header."
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content=_build_error_payload(status.HTTP_400_BAD_REQUEST, msg, msg),
            )
    return await call_next(request)


@app.exception_handler(HTTPException)
async def http_exception_handler(request: Request, exc: HTTPException):
    """Consistent error envelope preserving FastAPI 'detail' alongside structured 'error' metadata."""
    return JSONResponse(
        status_code=exc.status_code,
        content=_build_error_payload(exc.status_code, exc.detail),
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Consistent 422 validation envelope preserving Pydantic error details."""
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
        content=_build_error_payload(
            status.HTTP_422_UNPROCESSABLE_CONTENT,
            exc.errors(),
            "Request payload failed schema validation.",
        ),
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    """Centralized fallback handler preventing internal stack trace leaks."""
    logger.error("Unhandled server error on %s: %s", request.url.path, type(exc).__name__)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content=_build_error_payload(
            status.HTTP_500_INTERNAL_SERVER_ERROR,
            "Internal server error.",
            "Internal server error.",
        ),
    )


app.include_router(system.router)
app.include_router(auth.router)
app.include_router(profiles.router)
app.include_router(erp.router)
app.include_router(resume.router)
app.include_router(recommendations.router)
app.include_router(explainability.router)
