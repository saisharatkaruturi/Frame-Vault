"""Application settings, validated at startup (T-2221).

All configuration comes from environment variables (prefix ``FV_``) or a local
``.env`` file. Secrets are never hardcoded.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="FV_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    environment: Literal["dev", "test", "staging", "prod"] = "dev"
    database_url: SecretStr = Field(..., description="postgresql+psycopg://user:pass@host:port/db")

    # Sessions
    session_ttl_hours: int = Field(default=24 * 14, ge=1, le=24 * 90)
    cookie_secure: bool | None = None  # None -> derived from environment
    allowed_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])

    # Login throttling (per process; see DEVELOPMENT_STATUS limitations)
    login_max_failures: int = Field(default=5, ge=1)
    login_window_seconds: int = Field(default=300, ge=10)

    # Uploads and DOCX safety limits (FR-ING-3/4)
    upload_max_bytes: int = Field(default=20 * 1024 * 1024, ge=1024)
    upload_max_uncompressed_bytes: int = Field(default=200 * 1024 * 1024, ge=1024)
    upload_max_zip_entries: int = Field(default=10_000, ge=10)
    upload_max_compression_ratio: int = Field(default=100, ge=10)
    upload_max_pdf_pages: int = Field(default=2000, ge=1)
    registration_enabled: bool = True  # self-service sign-up (D-020); disable per environment
    storage_root: str = "./storage"

    # Background jobs (Postgres queue)
    job_lease_seconds: int = Field(default=300, ge=5)
    job_poll_seconds: float = Field(default=2.0, gt=0)

    # LLM providers (D-016). Keys are server-side only; never sent to the browser or logged.
    gemini_api_key: SecretStr | None = None
    openrouter_api_key: SecretStr | None = None
    llm_config_path: str = str(Path(__file__).resolve().parents[2] / "config" / "llm.toml")

    @field_validator("database_url")
    @classmethod
    def _postgres_only(cls, v: SecretStr) -> SecretStr:
        raw = v.get_secret_value()
        if not raw.startswith(("postgresql+psycopg://", "postgresql://")):
            raise ValueError("database_url must be a PostgreSQL URL (postgresql+psycopg://...)")
        return v

    @property
    def sqlalchemy_url(self) -> str:
        raw = self.database_url.get_secret_value()
        if raw.startswith("postgresql://"):
            raw = "postgresql+psycopg://" + raw[len("postgresql://"):]
        return raw

    @property
    def secure_cookies(self) -> bool:
        if self.cookie_secure is not None:
            return self.cookie_secure
        return self.environment in ("staging", "prod")


@lru_cache
def get_settings() -> Settings:
    return Settings()  # type: ignore[call-arg]
