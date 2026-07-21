"""Фабрика LLM-провайдера.

Выбор провайдера по конфигурации — смена LLM без изменения бизнес-кода
(принципы OCP/DIP). В stub-режиме или при отсутствии ключа возвращается
детерминированная заглушка.
"""

from __future__ import annotations

from functools import lru_cache

from app.core.config import get_settings
from app.llm.base import LLMProvider
from app.llm.stub_provider import StubLLMProvider


@lru_cache
def get_llm_provider() -> LLMProvider:
    settings = get_settings()

    if settings.use_stub_integrations:
        return StubLLMProvider()

    if settings.llm_provider == "anthropic":
        if not settings.anthropic_api_key:
            return StubLLMProvider()
        from app.llm.anthropic_provider import AnthropicProvider

        return AnthropicProvider(
            api_key=settings.anthropic_api_key,
            model=settings.llm_model,
            timeout=settings.llm_timeout_seconds,
        )

    if settings.llm_provider == "openai":
        if not settings.openai_api_key:
            return StubLLMProvider()
        from app.llm.openai_provider import OpenAIProvider

        return OpenAIProvider(
            api_key=settings.openai_api_key,
            model=settings.llm_model,
            timeout=settings.llm_timeout_seconds,
        )

    return StubLLMProvider()
