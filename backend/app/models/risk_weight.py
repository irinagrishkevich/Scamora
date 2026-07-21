"""Настраиваемые веса факторов Risk Engine (тюнинг без деплоя)."""

from __future__ import annotations

from sqlalchemy import Boolean, Float, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDMixin


class RiskWeight(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "risk_weights"

    factor: Mapped[str] = mapped_column(String(64), unique=True, nullable=False, index=True)
    weight: Mapped[float] = mapped_column(Float, nullable=False)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(255), nullable=True)
