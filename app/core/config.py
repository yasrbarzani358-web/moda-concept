from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Architectural Concept Process"
    environment: str = "development"
    bot_token: str = ""
    owner_telegram_ids: str = ""
    auto_claim_first_owner: bool = True
    admin_api_key: str | None = None
    database_url: str = "sqlite+aiosqlite:///./architectural_studio.db"
    redis_url: str = "redis://localhost:6379/0"
    webhook_url: str | None = None
    webhook_secret: str | None = None
    openai_api_key: str | None = None
    openrouter_api_key: str | None = None
    flux_api_key: str | None = None
    ideogram_api_key: str | None = None
    recraft_api_key: str | None = None
    openrouter_image_model: str = "sourceful/riverflow-v2.5-pro"
    openrouter_text_model: str = "nvidia/nemotron-3.5-content-safety:free"
    openrouter_video_model: str = "kwaivgi/kling-v3.0-pro"
    enable_mock_provider: bool = True
    enabled_providers: str = Field(default="mock")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def owner_ids(self) -> set[int]:
        return {int(item.strip()) for item in self.owner_telegram_ids.split(",") if item.strip()}

    @property
    def provider_names(self) -> list[str]:
        return [item.strip() for item in self.enabled_providers.split(",") if item.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
