
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    OMADA_BASE_URL: str
    OMADA_ID: str
    OMADA_API_KEY: str
    OMADA_VERIFY_SSL: bool = False

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
