from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    APP_NAME: str = "دستیار یادگیری ریاضی"
    LOG_LEVEL: str = "INFO"
    DATABASE_URL: str = "sqlite:///./data/app.db"

    AI_PROVIDER: str = "auto"
    OPENAI_API_KEY: str = ""
    OPENAI_BASE_URL: str = "https://api.openai.com/v1"
    OPENAI_MODEL: str = "gpt-4o-mini"
    OLLAMA_BASE_URL: str = "http://host.docker.internal:11434/v1"
    OLLAMA_MODEL: str = "qwen3:8b"
    OLLAMA_API_KEY: str = "ollama"
    AI_TIMEOUT_SECONDS: float = 180.0


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
