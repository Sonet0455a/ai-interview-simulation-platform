"""Environment-backed settings with strict validation."""

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_title: str = "Interview Studio"
    search_provider: str = Field(default="auto", pattern="^(auto|tavily|serpapi|google)$")
    tavily_api_key: SecretStr | None = None
    serpapi_api_key: SecretStr | None = None
    google_api_key: SecretStr | None = None
    google_cse_id: str | None = None
    search_timeout_seconds: float = Field(default=12.0, gt=0, le=60)
    max_search_results: int = Field(default=5, ge=1, le=10)


settings = Settings()
