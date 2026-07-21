"""Схемы проверок."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import AnalysisStatus, ObjectType, RiskLevel, ScamCategory
from app.schemas.common import ORMModel


class AnalyzeRequest(BaseModel):
    """Запрос на проверку объекта."""

    object_type: ObjectType
    content: str = Field(min_length=1, max_length=20_000, description="Текст/ссылка/значение")


class FactorOut(ORMModel):
    factor: str
    score: float
    weight: float
    confidence: float
    evidence: list[str]


class AnalysisOut(ORMModel):
    id: uuid.UUID
    object_type: ObjectType
    raw_input: str
    status: AnalysisStatus
    risk_score: int
    risk_level: RiskLevel
    scam_category: ScamCategory
    explanation: str | None
    created_at: datetime


class AnalysisDetailOut(AnalysisOut):
    factors: list[FactorOut] = []
