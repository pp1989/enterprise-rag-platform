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
    
    # Backblaze B2 Configurations
    # B2_ACCOUNT_ID: str
    # B2_ACCOUNT_KEY: str
    # B2_BUCKET_ID: str
    # B2_BUCKET_NAME: str
    
    # B2_KEY_ID: str = os.getenv("B2_KEY_ID")          # Application Key ID
    # B2_APPLICATION_KEY: str = os.getenv("B2_APPLICATION_KEY")  # Application Key
    # B2_ENDPOINT_URL: str = os.getenv("B2_ENDPOINT_URL")    # e.g., https://s3.us-west-004.backblazeb2.com
    # B2_BUCKET_NAME: str = os.getenv("B2_BUCKET_NAME")      # Your bucket name
    
    B2_KEY_ID: str         # Application Key ID
    B2_APPLICATION_KEY_ID: str   # Application Key
    B2_ENDPOINT_URL: str     # e.g., https://s3.us-west-004.backblazeb2.com
    B2_BUCKET_NAME: str     # Your bucket name
    
    OPENAI_API_KEY:str
    GEMINI_API_KEY:str
    PINECONE_API_KEY:str
    PINECONE_INDEX_NAME:str
    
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