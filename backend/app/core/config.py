from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg_async://bookdrop:bookdrop@localhost:5432/bookdrop"
    anthropic_api_key: str = ""
    jwt_secret_key: str = "dev-secret-change-in-production"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7
    open_library_base_url: str = "https://openlibrary.org"
    cors_origins: list[str] = ["http://localhost:3000"]


settings = Settings()
