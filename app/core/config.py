from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # For example: postgresql+psycopg2://user:password@localhost:5432/salesorganizer
    DATABASE_URL: str = "postgresql+psycopg2://postgres:pass123@localhost:5432/SalesOrganizer"
    DB_ECHO: bool = False
    
    MEDIA_ROOT: str = "uploaded_files"
    MEDIA_URL: str = "/media"

    class Config:
        env_file = ".env"


settings = Settings()
