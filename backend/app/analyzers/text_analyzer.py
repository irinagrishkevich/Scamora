"""Анализатор текста через LLM: категория мошенничества + признаки."""

from __future__ import annotations

import json

from app.analyzers.base import FactorResult
from app.llm.base import LLMMessage, LLMProvider
from app.llm.prompts.templates import TEXT_ANALYSIS_SYSTEM, TEXT_ANALYSIS_USER
from app.models.enums import ScamCategory

FACTOR = "text_ai"


class TextAnalyzer:
    """Определяет тип мошенничества и вероятность по тексту."""

    name = FACTOR

    def __init__(self, llm: LLMProvider) -> None:
        self._llm = llm

    async def analyze(self, payload: str) -> FactorResult:
        messages = [
            LLMMessage(role="system", content=TEXT_ANALYSIS_SYSTEM),
            LLMMessage(role="user", content=TEXT_ANALYSIS_USER.format(content=payload)),
        ]
        raw = await self._llm.complete(messages, temperature=0.0)
        data = self._parse(raw)

        category = self._to_category(data.get("category", "unknown"))
        score = float(data.get("score", 0.0))
        confidence = float(data.get("confidence", 0.5))
        signals = [str(s) for s in data.get("signals", [])]

        return FactorResult(
            factor=FACTOR,
            score=max(0.0, min(1.0, score)),
            confidence=max(0.0, min(1.0, confidence)),
            evidence=signals,
            meta={"category": category.value},
        )

    @staticmethod
    def _parse(raw: str) -> dict:
        try:
            start, end = raw.find("{"), raw.rfind("}")
            return json.loads(raw[start : end + 1]) if start != -1 else {}
        except (json.JSONDecodeError, ValueError):
            return {}

    @staticmethod
    def _to_category(value: str) -> ScamCategory:
        try:
            return ScamCategory(value)
        except ValueError:
            return ScamCategory.UNKNOWN
