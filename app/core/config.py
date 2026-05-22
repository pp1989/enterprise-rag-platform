from pydantic_settings import BaseSettings
from functools import lru_cache

class Settings(BaseSettings):

    APP_NAME: str = "Enterprise RAG Platform"

    API_V1_PREFIX: str = "/api/v1"

    POSTGRES_URL: str
    REDIS_URL: str

    OPENAI_API_KEY: str = ""

    class Config:
        env_file = ".env"

@lru_cache
def get_settings():
    return Settings()

settings = get_settings()