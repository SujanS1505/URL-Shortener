from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///./data.db"
    API_KEY: str = "supersecretkey123"
    LOG_FILE: str = "logs/app.log"
    HOSTNAME: str = "http://localhost:8000"

    class Config:
        env_file = ".env"

@lru_cache
def get_settings():
    return Settings()
