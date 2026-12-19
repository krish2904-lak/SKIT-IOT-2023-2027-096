"""
Centralized configuration management for F-096 FastAPI Backend & AI Service.
Reads all settings from environment variables with safe development defaults.
Never stores or logs real credentials or API keys in source code.
"""

import os
import secrets
from pathlib import Path
from typing import List


BASE_DIR = Path(__file__).resolve().parent.parent.parent.parent
AI_SERVICE_DIR = Path(__file__).resolve().parent.parent.parent

# Ephemeral runtime fallback secret for dev/test when JWT_SECRET_KEY is not set
_EPHEMERAL_JWT_SECRET = secrets.token_urlsafe(32)


class Settings:
    """Application configuration loaded from environment variables."""

    def __init__(self) -> None:
        self.app_name: str = "F-096 AI & Backend Service"
        self.version: str = "1.2.0"
        self.env: str = os.getenv("AI_SERVICE_ENV", "development")
        self.host: str = os.getenv("AI_SERVICE_HOST", "0.0.0.0")
        self.port: int = int(os.getenv("AI_SERVICE_PORT", "8000"))

        # Database configuration (SQLite local file or ':memory:' for isolated tests)
        default_db = f"sqlite:///{(AI_SERVICE_DIR / 'f096_ai_backend.db').as_posix()}"
        self.database_url: str = os.getenv("DATABASE_URL", default_db)

        # JWT Authentication configuration
        self.jwt_secret_key: str = os.getenv("JWT_SECRET_KEY", "") or _EPHEMERAL_JWT_SECRET
        self.jwt_algorithm: str = "HS256"
        self.jwt_expire_minutes: int = int(os.getenv("JWT_EXPIRE_MINUTES", "120"))

        # CORS configuration
        raw_origins = os.getenv("CORS_ORIGINS", "*")
        self.cors_origins: List[str] = (
            ["*"]
            if raw_origins.strip() == "*"
            else [o.strip() for o in raw_origins.split(",") if o.strip()]
        )

        # HTTP request size limits (6 MB raw body allows 5 MB resume upload + multipart headers)
        self.max_request_body_bytes: int = int(os.getenv("MAX_REQUEST_BODY_BYTES", str(6 * 1024 * 1024)))
        self.max_resume_file_bytes: int = 5 * 1024 * 1024

        # ERP integration mode ('mock' when real college ERP API credentials are absent)
        self.erp_mode: str = os.getenv("ERP_MODE", "mock")
        self.erp_api_url: str = os.getenv("ERP_API_URL", "")
        self.erp_api_key: str = os.getenv("ERP_API_KEY", "")

        # Optional internal service API key for gateway-to-service trust
        self.internal_api_key: str = os.getenv("AI_INTERNAL_API_KEY", "")

    @property
    def sqlite_path(self) -> str:
        """Extracts SQLite file path or ':memory:' from DATABASE_URL."""
        url = self.database_url.strip()
        if url.startswith("sqlite:///"):
            return url[len("sqlite:///"):]
        if url == "sqlite:///:memory:":
            return ":memory:"
        return url


settings = Settings()
