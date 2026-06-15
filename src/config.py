from pydantic_settings import BaseSettings
from pydantic import ConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # Database
    DATABASE_URL: str = "postgresql://user:password@db:5432/project_management_db"
    DB_NAME: str = "project_management_db"
    DB_USER: str = "user"
    DB_PASSWORD: str = "password"
    DB_HOST: str = "db"
    DB_PORT: int = 5432

    # JWT
    SECRET_KEY: str = "supersecretkeythatshouldbemorerandomandlongerinproduction"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30

    # App
    APP_ENV: str = "development"
    DEBUG: bool = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
