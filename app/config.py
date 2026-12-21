"""Application configuration sourced from environment variables and `.env`."""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed application settings.

    Environment variables map case-insensitively to field names, e.g.
    ``APP_PORT=9090`` sets :attr:`app_port`. Values from a local ``.env``
    file are loaded when present; real environment variables win.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "Task Manager API"
    app_env: str = "development"
    app_port: int = 8000
    log_level: str = "info"


@lru_cache
def get_settings() -> Settings:
    """Return a cached :class:`Settings` instance (safe as a FastAPI dependency)."""
    return Settings()
