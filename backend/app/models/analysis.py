"""Модели проверки (Analysis) и её факторов риска."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin
from app.db.types import GUID, JSONVariant
from app.models.enums import AnalysisStatus, ObjectType, RiskLevel, ScamCategory

if TYPE_CHECKING:
    from app.models.user import User


class Analysis(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "analyses"

    user_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    object_type: Mapped[ObjectType] = mapped_column(
        Enum(ObjectType, native_enum=False, length=16), nullable=False
    )
    # Исходный ввод (текст сообщения, ссылка, username и т.д.)
    raw_input: Mapped[str] = mapped_column(Text, nullable=False)

    status: Mapped[AnalysisStatus] = mapped_column(
        Enum(AnalysisStatus, native_enum=False, length=16),
        default=AnalysisStatus.PENDING,
        nullable=False,
    )
    risk_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    risk_level: Mapped[RiskLevel] = mapped_column(
        Enum(RiskLevel, native_enum=False, length=16),
        default=RiskLevel.LOW,
        nullable=False,
    )
    scam_category: Mapped[ScamCategory] = mapped_column(
        Enum(ScamCategory, native_enum=False, length=16),
        default=ScamCategory.UNKNOWN,
        nullable=False,
    )
    explanation: Mapped[str | None] = mapped_column(Text, nullable=True)
    error: Mapped[str | None] = mapped_column(String(500), nullable=True)

    user: Mapped[User] = relationship(back_populates="analyses")
    factors: Mapped[list[AnalysisFactor]] = relationship(
        back_populates="analysis", cascade="all, delete-orphan"
    )


class AnalysisFactor(Base, UUIDMixin, TimestampMixin):
    """Отдельный фактор, вошедший в итоговый Risk Score (для прозрачности)."""

    __tablename__ = "analysis_factors"

    analysis_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("analyses.id", ondelete="CASCADE"), index=True
    )
    factor: Mapped[str] = mapped_column(String(64), nullable=False)
    score: Mapped[float] = mapped_column(Float, nullable=False)
    weight: Mapped[float] = mapped_column(Float, nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    evidence: Mapped[list[str]] = mapped_column(JSONVariant, default=list, nullable=False)

    analysis: Mapped[Analysis] = relationship(back_populates="factors")
