from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):

    # Redis / Celery
    CELERY_BROKER_URL:      str = "redis://redis:6379/0"
    CELERY_RESULT_BACKEND:  str = "redis://redis:6379/0"

    # Database
    DATABASE_URL:           str = ""
    DATABASE_URL_SYNC:      str = ""

    # API Keys
    YOUTUBE_API_KEY:        str = ""
    OPENAI_API_KEY:         str = ""

    # App
    DEBUG:                  bool = False
    APP_ENV:                str = "development"

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )


@lru_cache
def get_settings():
    return Settings()


settings = get_settings()