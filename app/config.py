"""
Application configuration — single source of truth for all settings.

Loads secrets from .env, exposes a typed `settings` object used everywhere.
"""

import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()  # reads .env into environment variables


class ConfigurationError(Exception):
    """Raised when required configuration is missing or invalid."""


@dataclass(frozen=True)
class Settings:
    """Immutable application settings."""

    gemini_api_key: str
    database_url: str
    gemini_models: tuple = (
        "gemini-3.5-flash",        # primary
        "gemini-3.5-flash-lite",   # fallback 1 (lighter, less contended))
    )
    max_upload_mb: int = 20
    max_agent_retries: int = 3


def load_settings() -> Settings:
    """Build settings from environment. Fails loudly if secrets are missing."""
    gemini_api_key = os.getenv("GEMINI_API_KEY", "").strip()
    database_url = os.getenv("DATABASE_URL", "").strip()

    if not gemini_api_key:
        raise ConfigurationError(
            "GEMINI_API_KEY is missing. Add it to your .env file. "
            "Get a free key at https://aistudio.google.com"
        )
    if not database_url:
        raise ConfigurationError(
            "DATABASE_URL is missing. Add your Neon connection string to .env "
            "(remember: postgresql+asyncpg://...)"
        )
    if not database_url.startswith("postgresql+asyncpg://"):
        raise ConfigurationError(
            "DATABASE_URL must start with postgresql+asyncpg:// — "
            "Neon gives postgresql://, you must add +asyncpg"
        )

    return Settings(gemini_api_key=gemini_api_key, database_url=database_url)


# Single shared instance — every module imports this
settings = load_settings()