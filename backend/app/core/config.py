from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Application
    APP_ENV: str = "development"

    # Database
    DATABASE_URL: str

    # Security
    HASH_SCHEME: str
    SECRET_KEY: str # Пока не используется, но задел на будущее (JWT)
    ARGON2_TIME_COST: int
    ARGON2_MEMORY_COST: int
    ARGON2_PARALLELISM: int

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()