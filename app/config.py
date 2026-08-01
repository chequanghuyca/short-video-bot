from functools import lru_cache

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    app_name: str = "Short Video Bot"
    app_version: str = "0.1.0"
    app_env: str = "development"
    app_api_key: SecretStr | None = None

    openrouter_api_key: SecretStr | None = None
    openrouter_model: str = "nvidia/nemotron-3-ultra-550b-a55b:free"
    openrouter_base_url: str = "https://openrouter.ai/api/v1"
    openrouter_app_url: str = "http://localhost:8000"
    openrouter_app_name: str = "Short Video Bot"

    request_timeout_seconds: float = Field(default=30.0, ge=1, le=120)
    llm_timeout_seconds: float = Field(default=180.0, ge=10, le=600)
    max_urls: int = Field(default=3, ge=1, le=10)
    max_source_bytes: int = Field(default=2_000_000, ge=10_000, le=10_000_000)
    max_source_chars: int = Field(default=30_000, ge=1_000, le=200_000)
    max_total_source_chars: int = Field(default=60_000, ge=1_000, le=500_000)
    max_media_assets_per_source: int = Field(default=12, ge=1, le=20)
    max_redirects: int = Field(default=3, ge=0, le=10)
    max_concurrent_generations: int = Field(default=2, ge=1, le=20)

    @property
    def openrouter_configured(self) -> bool:
        return bool(self.openrouter_api_key and self.openrouter_api_key.get_secret_value())

    @property
    def app_auth_enabled(self) -> bool:
        return bool(self.app_api_key and self.app_api_key.get_secret_value())


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
