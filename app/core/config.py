from pydantic import BaseSettings


class Settings(BaseSettings):
    # For example: postgresql+psycopg2://user:password@localhost:5432/salesorganizer
    DATABASE_URL: str = "postgresql+psycopg2://postgres:postgres@localhost:5432/salesorganizer"
    DB_ECHO: bool = False

    class Config:
        env_file = ".env"


settings = Settings()
