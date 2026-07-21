"""Абстракция над LLM-провайдером.

Позволяет менять провайдера (OpenAI / Anthropic) без изменения бизнес-кода.
Конкретные реализации и фабрика добавляются на этапе 4.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from pydantic import BaseModel


class LLMMessage(BaseModel):
    """Одно сообщение в диалоге с моделью."""

    role: str  # system | user | assistant
    content: str


@runtime_checkable
class LLMProvider(Protocol):
    """Единый интерфейс для любого LLM-провайдера."""

    model: str

    async def complete(
        self, messages: list[LLMMessage], *, temperature: float = 0.0
    ) -> str:  # pragma: no cover - контракт
        """Вернуть текстовый ответ модели на переданные сообщения."""
        ...
