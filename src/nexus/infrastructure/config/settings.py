"""Typed application settings, sourced from environment variables (prefix ``NEXUS_``).

Nothing is hardcoded: database URLs, secrets, and provider config are all injected.
"""

from __future__ import annotations

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="NEXUS_", env_file=".env", extra="ignore")

    env: str = "development"

    # Persistence
    database_url: str = "postgresql+asyncpg://nexus:nexus@localhost:5432/nexus"

    # Cache / broker
    redis_url: str = "redis://localhost:6379/0"

    # Auth
    jwt_secret: str = "dev-secret-change-me"
    oauth_issuer: str = ""
    oauth_client_id: str = ""
    oauth_client_secret: str = ""

    # Models (ADR-0003)
    model_primary: str = "claude-opus-4-8"
    model_fallback: str = "gpt-4o"

    @property
    def is_production(self) -> bool:
        return self.env.lower() in {"production", "prod"}


@lru_cache
def get_settings() -> Settings:
    """Return a process-wide cached Settings instance."""
    return Settings()
