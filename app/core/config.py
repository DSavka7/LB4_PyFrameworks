"""Application settings loaded from environment variables."""

from functools import lru_cache

from pydantic import Field, HttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Centralized application configuration."""

    # Application
    app_name: str = "GeoIP Service"
    api_prefix: str = "/api/v1"
    environment: str = Field("development", alias="ENVIRONMENT")
    debug: bool = False
    testing: bool = False

    # Security
    jwt_secret_key: str = Field(..., alias="JWT_SECRET_KEY")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = Field(30, alias="ACCESS_TOKEN_EXPIRE_MINUTES")
    access_token_cookie_name: str = "geoip_access_token"
    session_cookie_name: str = "geoip_session"

    # Database
    mongodb_uri: str = Field(..., alias="MONGODB_URI")
    mongodb_db_name: str = Field("geoip_service", alias="MONGODB_DB_NAME")

    # External Service
    geolocation_base_url: HttpUrl = Field("https://ipwho.is", alias="GEOLOCATION_BASE_URL")
    request_timeout_seconds: float = Field(10.0, alias="REQUEST_TIMEOUT_SECONDS")

    # Logging & Frontend
    log_level: str = Field("INFO", alias="LOG_LEVEL")
    history_page_limit: int = 10

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
        populate_by_name=True,
    )

    @field_validator("jwt_secret_key")
    @classmethod
    def _validate_secret_key(cls, value: str) -> str:
        if len(value) < 32:
            raise ValueError("JWT_SECRET_KEY must be at least 32 characters long.")
        return value

    @property
    def is_production(self) -> bool:
        return self.environment.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()