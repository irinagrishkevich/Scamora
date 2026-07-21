"""Контракт анализатора (Strategy) и общий результат-фактор.

Каждый анализатор (текст, ссылка, файл, изображение, крипта) реализует
`Analyzer` и возвращает `FactorResult`, который затем агрегирует Risk Engine.
Реализации добавляются на этапе 4.
"""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from pydantic import BaseModel, Field


class FactorResult(BaseModel):
    """Унифицированный результат одного фактора риска."""

    factor: str = Field(..., description="Идентификатор фактора, напр. 'text_ai'")
    score: float = Field(..., ge=0.0, le=1.0, description="Нормализованная оценка 0..1")
    confidence: float = Field(1.0, ge=0.0, le=1.0, description="Уверенность 0..1")
    evidence: list[str] = Field(
        default_factory=list, description="Признаки для объяснения пользователю"
    )
    meta: dict[str, Any] = Field(default_factory=dict)


@runtime_checkable
class Analyzer(Protocol):
    """Стратегия анализа конкретного типа объекта."""

    name: str

    async def analyze(self, payload: Any) -> FactorResult:  # pragma: no cover - контракт
        """Проанализировать объект и вернуть фактор риска."""
        ...
