import os

from dotenv import load_dotenv

from dataclasses import dataclass

load_dotenv()

@dataclass(frozen=True)
class Settings:
    DATABASE_URL: str
    cors_allowed_origin: list[str]
    REDIS_URL: str
    CACHE_TTL_SECONDS: int

def get_settings() -> Settings:
    return Settings(
        DATABASE_URL = os.environ["DATABASE_URL"],
        cors_allowed_origin = os.getenv("CORS_ALLOWED_ORIGINS", "").split(","),
        REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0"),
        CACHE_TTL_SECONDS = 60
    )
