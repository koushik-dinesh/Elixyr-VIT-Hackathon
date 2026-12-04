from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    coc_api_key: str = ""
    gemini_api_key: str = ""
    gemini_model: str = "gemini-1.5-flash"

    backend_host: str = "0.0.0.0"
    backend_port: int = 8000

    database_url: str = "sqlite+aiosqlite:///./elixyr.db"
    secret_key: str = "change-me-in-production"

    debug: bool = False
    replay_mode: bool = False

    cors_origins: list[str] = ["*"]


@lru_cache
def get_settings() -> Settings:
    return Settings()
