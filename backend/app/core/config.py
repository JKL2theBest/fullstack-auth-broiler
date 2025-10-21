from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Application
    APP_ENV: str = "development"

    # Database
    DATABASE_URL: str

    # Security & JWT Configuration
    HASH_SCHEME: str
    SECRET_KEY: str
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    # Argon2id Parameters
    ARGON2_TIME_COST: int
    ARGON2_MEMORY_COST: int
    ARGON2_PARALLELISM: int

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
