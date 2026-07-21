"""Risk Engine — взвешенная агрегация факторов в итоговый Risk Score."""

from __future__ import annotations

from pydantic import BaseModel

from app.analyzers.base import FactorResult
from app.models.enums import RiskLevel
from app.risk.factors import DEFAULT_WEIGHTS


class ScoredFactor(BaseModel):
    factor: str
    score: float
    weight: float
    confidence: float
    evidence: list[str]


class RiskAssessment(BaseModel):
    risk_score: int  # 0..100
    risk_level: RiskLevel
    factors: list[ScoredFactor]

    @property
    def all_evidence(self) -> list[str]:
        out: list[str] = []
        for f in self.factors:
            out.extend(f.evidence)
        return out


def _level(score: int) -> RiskLevel:
    if score >= 80:
        return RiskLevel.CRITICAL
    if score >= 55:
        return RiskLevel.HIGH
    if score >= 30:
        return RiskLevel.MEDIUM
    return RiskLevel.LOW


class RiskEngine:
    """Считает Risk Score как нормализованную взвешенную сумму факторов.

    Эффективный вес фактора = weight × confidence. Итог нормализуется на сумму
    эффективных весов присутствующих факторов, чтобы отсутствие части факторов
    не занижало оценку искусственно.
    """

    def __init__(self, weights: dict[str, float] | None = None) -> None:
        self._weights = weights or DEFAULT_WEIGHTS

    def evaluate(self, results: list[FactorResult]) -> RiskAssessment:
        scored: list[ScoredFactor] = []
        weighted_sum = 0.0
        total_effective_weight = 0.0

        for r in results:
            weight = self._weights.get(r.factor, 0.0)
            if weight <= 0.0:
                continue
            effective = weight * r.confidence
            weighted_sum += r.score * effective
            total_effective_weight += effective
            scored.append(
                ScoredFactor(
                    factor=r.factor,
                    score=r.score,
                    weight=weight,
                    confidence=r.confidence,
                    evidence=r.evidence,
                )
            )

        normalized = (weighted_sum / total_effective_weight) if total_effective_weight else 0.0
        risk_score = int(round(normalized * 100))
        return RiskAssessment(
            risk_score=risk_score, risk_level=_level(risk_score), factors=scored
        )
