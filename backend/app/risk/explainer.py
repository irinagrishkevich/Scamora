"""Генерация человекочитаемого объяснения риска через LLM."""

from __future__ import annotations

from app.llm.base import LLMMessage, LLMProvider
from app.llm.prompts.templates import EXPLANATION_SYSTEM, EXPLANATION_USER
from app.models.enums import ScamCategory
from app.risk.engine import RiskAssessment


class RiskExplainer:
    def __init__(self, llm: LLMProvider) -> None:
        self._llm = llm

    async def explain(
        self, assessment: RiskAssessment, category: ScamCategory
    ) -> str:
        evidence = assessment.all_evidence
        if not evidence:
            return "Явных признаков мошенничества не обнаружено."

        messages = [
            LLMMessage(role="system", content=EXPLANATION_SYSTEM),
            LLMMessage(
                role="user",
                content=EXPLANATION_USER.format(
                    risk_score=assessment.risk_score,
                    risk_level=assessment.risk_level.value,
                    category=category.value,
                    evidence="\n".join(f"- {e}" for e in evidence),
                ),
            ),
        ]
        return await self._llm.complete(messages, temperature=0.2)
