from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+psycopg2://civiclens_user:changeme@localhost:5432/civiclens"

    jwt_secret: str = "changeme-generate-a-long-random-string"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 60

    ai_provider: str = "local"
    ai_api_key: str = ""
    gemini_api_key: str = ""
    ai_confidence_threshold: float = 0.6

    sla_hours_p1: float = 24
    sla_hours_p2: float = 72
    sla_hours_p3: float = 168
    sla_hours_p4: float = 336
    sla_at_risk_threshold: float = 0.8

    storage_provider: str = "local"
    storage_bucket: str = ""
    cloudinary_cloud_name: str = ""
    cloudinary_api_key: str = ""
    cloudinary_api_secret: str = ""

    email_api_key: str = ""
    email_provider: str = "console"
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_username: str = ""
    smtp_password: str = ""
    smtp_from_email: str = ""
    smtp_use_tls: bool = True

    cors_origins: str = "http://localhost:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
