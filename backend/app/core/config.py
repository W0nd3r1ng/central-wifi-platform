
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    OMADA_BASE_URL: str = ""
    OMADA_ID: str = ""
    OMADA_API_KEY: str = ""
    OMADA_VERIFY_SSL: bool = False
    DATABASE_URL: str = "sqlite:///./central_wifi.db"
    JWT_SECRET: str = "change-me-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_ACCESS_MINUTES: int = 60
    CREDENTIAL_ENCRYPTION_KEY: str = ""
    BOOTSTRAP_ADMIN_EMAIL: str = ""
    BOOTSTRAP_ADMIN_PASSWORD: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
