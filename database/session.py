import os
from pydantic import BaseSettings, Field


class Settings(BaseSettings):
    APP_NAME: str = "دستیار یادگیری ریاضی"
    API_AI_PROVIDER: str = Field(default="", env="API_AI_PROVIDER")  # e.g. "openai", or empty for fallback
    API_AI_KEY: str = Field(default="", env="API_AI_KEY")  # AI API key

    DATABASE_URL: str = "sqlite+aiosqlite:///./app.db"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
