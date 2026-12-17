"""Application configuration for Pathways Bengaluru."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
INSTANCE_DIR = BASE_DIR / "instance"
INSTANCE_DIR.mkdir(parents=True, exist_ok=True)

load_dotenv(BASE_DIR / ".env")


def _normalize_database_url(raw_url: str | None) -> str:
    """Normalize DATABASE_URL for SQLAlchemy and fall back to local SQLite."""
    if not raw_url or not raw_url.strip():
        db_path = INSTANCE_DIR / "pathways_bengaluru.db"
        return f"sqlite:///{db_path.as_posix()}"

    cleaned = raw_url.strip()
    if cleaned.startswith("postgres://"):
        cleaned = cleaned.replace("postgres://", "postgresql://", 1)
    return cleaned


def _parse_origins(raw_origins: str | None) -> list[str]:
    """Parse comma-separated CORS origins into a clean list."""
    if not raw_origins or not raw_origins.strip():
        return ["http://127.0.0.1:5000", "http://localhost:5000"]
    return [origin.strip() for origin in raw_origins.split(",") if origin.strip()]


class Config:
    """Base configuration loaded from environment variables."""

    SECRET_KEY = os.getenv("SECRET_KEY") or "dev-only-change-before-production"
    FLASK_ENV = os.getenv("FLASK_ENV", "development")

    SQLALCHEMY_DATABASE_URI = _normalize_database_url(os.getenv("DATABASE_URL"))
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}

    # AI Companion (OpenAI)
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"

    # Google Maps Platform & Places API (New)
    GOOGLE_PLACES_API_KEY = os.getenv("GOOGLE_PLACES_API_KEY", "").strip()
    GOOGLE_MAPS_JS_API_KEY = os.getenv("GOOGLE_MAPS_JS_API_KEY", "").strip()

    # Security, CORS, and Rate Limiting
    CORS_ALLOWED_ORIGINS = _parse_origins(os.getenv("CORS_ALLOWED_ORIGINS"))
    RATELIMIT_ENABLED = True
    RATELIMIT_STORAGE_URI = os.getenv("RATELIMIT_STORAGE_URI", "memory://")
    RATELIMIT_DEFAULT = os.getenv("RATELIMIT_DEFAULT", "120 per hour")
    RATELIMIT_CHAT = os.getenv("RATELIMIT_CHAT", "20 per minute")
    RATELIMIT_PLACES = os.getenv("RATELIMIT_PLACES", "30 per minute")

    # Caching window for provider-sourced Google Places results (in seconds)
    PLACES_CACHE_TTL_SECONDS = int(os.getenv("PLACES_CACHE_TTL_SECONDS", "1800"))

    JSON_SORT_KEYS = False


class TestingConfig(Config):
    """Configuration isolated for automated pytest runs."""

    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    RATELIMIT_ENABLED = False
    OPENAI_API_KEY = ""
    GOOGLE_PLACES_API_KEY = ""
    GOOGLE_MAPS_JS_API_KEY = ""
