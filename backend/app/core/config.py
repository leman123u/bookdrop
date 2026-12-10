from pydantic import field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_INSECURE_JWT_DEFAULT = "dev-secret-change-in-production"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    environment: str = "development"
    database_url: str = "postgresql+psycopg_async://bookdrop:bookdrop@localhost:5432/bookdrop"
    anthropic_api_key: str = ""
    jwt_secret_key: str = _INSECURE_JWT_DEFAULT
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 7
    open_library_base_url: str = "https://openlibrary.org"
    firebase_credentials_path: str = ""
    firebase_project_id: str = ""
    cors_origins: list[str] = ["http://localhost:3000"]

    @field_validator("environment")
    @classmethod
    def normalise_environment(cls, v: str) -> str:
        return v.strip().lower()

    @model_validator(mode="after")
    def validate_secrets(self) -> "Settings":
        if self.environment == "production":
            if self.jwt_secret_key == _INSECURE_JWT_DEFAULT:
                raise ValueError("JWT_SECRET_KEY must be set to a strong secret in production")
            if not self.anthropic_api_key:
                raise ValueError("ANTHROPIC_API_KEY must be set in production")
        return self

    @property
    def is_production(self) -> bool:
        return self.environment == "production"


settings = Settings()
