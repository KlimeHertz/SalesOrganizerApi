from pydantic_settings import BaseSettings
import os


class Settings(BaseSettings):
    # For example: postgresql+psycopg2://user:password@localhost:5432/salesorganizer
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql+psycopg2://postgres:pass123@localhost:5432/SalesOrganizer")
    DB_ECHO: bool = False
    
    MEDIA_ROOT: str = os.getenv("MEDIA_ROOT", "uploaded_files")
    MEDIA_URL: str = os.getenv("MEDIA_URL", "/media")

    class Config:
        env_file = ".env"


settings = Settings()
