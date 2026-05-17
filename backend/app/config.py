# Tamas Lippenyi
# 2026-05-17
# lippi@lippi.hu
#
# Centralized application configuration using Pydantic Settings.
# All values come from environment variables (or .env file in dev).
# Configuration is validated at startup so missing/invalid values fail fast.

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Application
    app_env: str = "production"
    log_level: str = "info"
    secret_key: str
    admin_password: str
    session_ttl_seconds: int = 28800

    # Database
    database_url: str = "sqlite+aiosqlite:////config/plex_retention.db"

    # Plex — can also be set via the admin UI and stored in the DB
    plex_url: str = ""
    plex_token: str = ""

    # Internal paths
    config_dir: str = "/config"
    quarantine_dir: str = "/quarantine"

    @field_validator("log_level")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        allowed = {"debug", "info", "warning", "error", "critical"}
        if v.lower() not in allowed:
            raise ValueError(f"log_level must be one of {allowed}")
        return v.lower()

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"


settings = Settings()
