"""Конфигурация Telegram-бота."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class BotSettings(BaseSettings):
    """Настройки бота из окружения / .env."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    telegram_bot_token: str = ""
    backend_api_url: str = "http://backend:8000"
    log_level: str = "INFO"


@lru_cache
def get_bot_settings() -> BotSettings:
    return BotSettings()
