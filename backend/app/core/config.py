"""Application settings."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.constants import DEFAULT_SLOT_LABELS, WEEK_DAYS


class Settings(BaseSettings):
    """Environment-backed application settings."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    app_name: str = "AI College Timetable Generator API"
    app_env: str = "development"
    mongo_uri: str = "mongodb://localhost:27017"
    mongo_db: str = "college_timetable"
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    week_days: list[str] = Field(default_factory=lambda: WEEK_DAYS.copy())
    slot_labels: list[str] = Field(default_factory=lambda: DEFAULT_SLOT_LABELS.copy())

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    """Return a cached settings object."""

    return Settings()

