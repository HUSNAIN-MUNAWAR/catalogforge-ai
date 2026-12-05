from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "CatalogForge AI"
    api_prefix: str = "/api/v1"
    environment: str = "local"
    database_url: str = "sqlite:///./catalogforge.db"
    redis_url: str = "redis://localhost:6379/0"
    jwt_secret: str = "catalogforge-local-demo-secret-32bytes-minimum"
    jwt_expire_minutes: int = 1440
    storage_backend: str = "local"
    local_storage_path: str = "../demo_data/source_documents"
    ocr_provider: str = "deterministic"
    llm_provider: str = "deterministic"
    demo_mode: bool = True
    model_config = SettingsConfigDict(env_file="../.env", extra="ignore")

    def validate_runtime_security(self) -> None:
        """Fail closed when production is configured with demo security or providers."""
        if self.environment.lower() not in {"production", "prod"}:
            return
        if len(self.jwt_secret) < 32 or "demo" in self.jwt_secret.lower() or "local" in self.jwt_secret.lower():
            raise ValueError("production requires a unique JWT secret of at least 32 characters")
        if self.demo_mode:
            raise ValueError("production requires demo_mode=false")
        if self.llm_provider.lower() == "deterministic":
            raise ValueError("production requires a configured non-deterministic llm_provider")
        if self.ocr_provider.lower() == "deterministic":
            raise ValueError("production requires a configured non-deterministic ocr_provider")
        if self.storage_backend.lower() == "local":
            raise ValueError("production requires managed object storage")
        if not self.database_url.lower().startswith("postgresql"):
            raise ValueError("production requires PostgreSQL")
        if not 1 <= self.jwt_expire_minutes <= 60:
            raise ValueError("production JWT expiry must be between 1 and 60 minutes")

    @property
    def storage_path(self) -> Path:
        return Path(self.local_storage_path).resolve()


@lru_cache
def get_settings() -> Settings:
    return Settings()
