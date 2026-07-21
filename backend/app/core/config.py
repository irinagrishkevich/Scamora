"""Конфигурация приложения на основе переменных окружения (Pydantic Settings)."""

from functools import lru_cache

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Единый источник конфигурации. Значения читаются из окружения / .env."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # ── Общее ───────────────────────────────────────────
    environment: str = "development"
    project_name: str = "Scamora"
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"

    # ── PostgreSQL ──────────────────────────────────────
    postgres_host: str = "postgres"
    postgres_port: int = 5432
    postgres_user: str = "scamora"
    postgres_password: str = "scamora"
    postgres_db: str = "scamora"
    database_url: str | None = None

    # ── Redis ───────────────────────────────────────────
    redis_host: str = "redis"
    redis_port: int = 6379
    redis_db: int = 0

    # ── Безопасность ────────────────────────────────────
    secret_key: str = "change_me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 15
    refresh_token_expire_days: int = 7
    data_encryption_key: str = "change_me"
    rate_limit_per_minute: int = 60

    # ── CORS ────────────────────────────────────────────
    backend_cors_origins: str = "http://localhost:3000"

    # ── LLM ─────────────────────────────────────────────
    llm_provider: str = "anthropic"
    llm_model: str = "claude-sonnet-5"
    llm_timeout_seconds: int = 30
    openai_api_key: str = ""
    anthropic_api_key: str = ""

    # ── Внешние интеграции ──────────────────────────────
    use_stub_integrations: bool = True

    @computed_field  # type: ignore[prop-decorator]
    @property
    def sqlalchemy_database_uri(self) -> str:
        """Строка подключения к БД (асинхронный драйвер)."""
        if self.database_url:
            return self.database_url
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @computed_field  # type: ignore[prop-decorator]
    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.backend_cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    """Кэшированный доступ к настройкам (один инстанс на процесс)."""
    return Settings()
