from functools import lru_cache
from typing import List

from pydantic import AliasChoices, Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):

    # ── Database ──────────────────────────────────────────────────────────
    DATABASE_URL: SecretStr
    DB_POOL_SIZE: int = 10

    # ── JWT ───────────────────────────────────────────────────────────────
    SECRET_KEY: SecretStr
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE: int = Field(
        default=30,
        validation_alias=AliasChoices("ACCESS_TOKEN_EXPIRE", "ACCESS_TOKEN_EXPIRE_MINUTES"),
        description="Access token expiration in minutes",
    )
    REFRESH_TOKEN_EXPIRE: int = Field(
        default=7,
        validation_alias=AliasChoices("REFRESH_TOKEN_EXPIRE", "REFRESH_TOKEN_EXPIRE_DAYS"),
        description="Refresh token expiration in days",
    )

    # ── Redis ─────────────────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost"

    # ── Email ─────────────────────────────────────────────────────────────
    SMTP_HOST: str = "localhost"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASS: SecretStr = SecretStr("")

    # ── App ───────────────────────────────────────────────────────────────
    APP_NAME: str = "LightChat"
    DEBUG: bool = False
    CORS_ORIGINS: List[str] = []

    # ── Upload ────────────────────────────────────────────────────────────
    MAX_UPLOAD_SIZE_BYTES: int = 5 * 1024 * 1024
    MEDIA_TYPES: List[str] = [
        "image/jpeg", "image/png", "video/mp4", "application/pdf"
    ]

    # ── Pagination ────────────────────────────────────────────────────────
    POSTS_PER_PAGE: int = 10
    COMMENTS_PER_PAGE: int = 20
    CHATS_PER_PAGE: int = 10
    MESSAGES_PER_PAGE: int = 20
    NOTIFICATIONS_PER_PAGE: int = 10
    TODOS_PER_PAGE: int = 10
    MEDIA_PER_PAGE: int = 20
    REPORTS_PER_PAGE: int = 10

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )


@lru_cache()
def get_settings() -> Settings:
    return Settings()


# Convenience singleton — import this everywhere
settings: Settings = get_settings()
