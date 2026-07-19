"""Typed settings loaded from .env and environment variables."""
from functools import lru_cache
from pathlib import Path
from typing import Literal
from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    """Runtime configuration; credentials are validated by components on use."""
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")
    app_name: str = "multi-agent-ai-travel-planner"
    app_env: Literal["development", "test", "staging", "production"] = "development"
    log_level: str = "INFO"
    log_dir: Path = Field(default=Path("logs"))
    llm_provider: Literal["openai", "azure_openai"] = "openai"
    openai_api_key: SecretStr | None = None
    openai_model: str = "gpt-5.5"
    azure_openai_api_key: SecretStr | None = None
    azure_openai_endpoint: str | None = None
    azure_openai_api_version: str = "2024-10-21"
    azure_openai_deployment: str | None = None
    qdrant_url: str = "http://localhost:6333"
    qdrant_api_key: SecretStr | None = None
    qdrant_collection_name: str = "travel_memories"
    qdrant_embedding_model: str = "text-embedding-3-small"
    request_timeout_seconds: float = Field(default=30, gt=0, le=300)

    @property
    def llm_is_configured(self) -> bool:
        if self.llm_provider == "openai":
            return self.openai_api_key is not None
        return bool(self.azure_openai_api_key and self.azure_openai_endpoint and self.azure_openai_deployment)

@lru_cache
def get_settings() -> Settings:
    """Return one settings instance per process."""
    return Settings()
