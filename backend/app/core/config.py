"""
Application Configuration

This module centralizes all application settings.
Configuration values are loaded from backend/.env using Pydantic Settings.

Author: Vinaya V R
Project: Distributed Job Scheduler
"""

from functools import lru_cache

from pydantic import Field, PositiveInt
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables.
    """

    # ------------------------------------------------------------------
    # Application
    # ------------------------------------------------------------------
    APP_NAME: str = "Distributed Job Scheduler"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # ------------------------------------------------------------------
    # Database
    # ------------------------------------------------------------------
    DATABASE_URL: str = Field(...)

    # ------------------------------------------------------------------
    # Security
    # ------------------------------------------------------------------
    SECRET_KEY: str = Field(..., min_length=32)
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: PositiveInt = 30

    # ------------------------------------------------------------------
    # Worker Configuration
    # ------------------------------------------------------------------
    WORKER_POLL_INTERVAL: PositiveInt = 5
    HEARTBEAT_INTERVAL: PositiveInt = 30
    REAPER_INTERVAL: PositiveInt = 60

    # ------------------------------------------------------------------
    # Queue Defaults
    # ------------------------------------------------------------------
    DEFAULT_MAX_RETRIES: PositiveInt = 5
    DEFAULT_QUEUE_CONCURRENCY: PositiveInt = 5
    DEFAULT_JOB_PRIORITY: int = 5

    # ------------------------------------------------------------------
    # Logging
    # ------------------------------------------------------------------
    LOG_LEVEL: str = "INFO"

    # ------------------------------------------------------------------
    # API
    # ------------------------------------------------------------------
    API_V1_PREFIX: str = "/api/v1"

    # ------------------------------------------------------------------
    # CORS
    # ------------------------------------------------------------------
    ALLOWED_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    # ------------------------------------------------------------------
    # Pydantic Settings Configuration
    # ------------------------------------------------------------------
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    """
    Returns a cached Settings instance.
    """
    return Settings()


settings = get_settings()