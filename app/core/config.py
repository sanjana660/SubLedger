from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "SubLedger"
    api_prefix: str = ""
    database_url: str = "sqlite:///./subledger.db"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
