from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "CloudOps"
    app_version: str = "0.1.0"
    environment: str = "development"

    database_url: str

    monitor_interval_seconds: int = 15
    request_timeout_seconds: int = 5
    failure_threshold: int = 3

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore",
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
