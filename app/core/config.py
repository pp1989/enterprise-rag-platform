from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache
# import os
# from dotenv import load_dotenv
# load_dotenv()

class Settings(BaseSettings):
    APP_NAME: str
    API_V1_PREFIX: str
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int
    
    
    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "extra": "ignore",
    }

@lru_cache
def get_settings():
    print("Loading settings...")
    return Settings()

settings = get_settings()