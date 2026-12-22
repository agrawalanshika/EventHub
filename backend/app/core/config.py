from typing import Literal
from zoneinfo import ZoneInfo

from pydantic import SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", extra="ignore", hide_input_in_errors=True
    )
    database_url: SecretStr
    jwt_secret: SecretStr
    event_timezone: str = "Asia/Kolkata"
    chat_base_url: str = "http://127.0.0.1:8089/v1"
    chat_model: str = ""
    chat_api_key: SecretStr = SecretStr("")
    embedding_model: str = "all-MiniLM-L6-v2"
    embedding_dimensions: int = 384
    policy_corpus: Literal["demo", "official"] = "demo"
    openai_api_key: SecretStr = SecretStr("")
    openai_base_url: str = "https://api.openai.com/v1"

    @field_validator("jwt_secret")
    @classmethod
    def valid_key(cls, v):
        if len(v.get_secret_value()) < 32:
            raise ValueError("JWT_SECRET requires at least 32 characters")
        return v


settings = Settings()  # pyright: ignore[reportCallIssue]  # loaded from environment
zone = ZoneInfo(settings.event_timezone)
