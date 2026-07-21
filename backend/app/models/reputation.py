"""Репутация объектов (username / phone / email / wallet / site / company)."""

from __future__ import annotations

from sqlalchemy import Enum, Float, Integer, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base, TimestampMixin, UUIDMixin
from app.models.enums import ObjectType


class ReputationEntity(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "reputation_entities"
    __table_args__ = (
        UniqueConstraint("object_type", "value", name="uq_reputation_type_value"),
    )

    object_type: Mapped[ObjectType] = mapped_column(
        Enum(ObjectType, native_enum=False, length=16), nullable=False, index=True
    )
    # Может хранить зашифрованное значение для чувствительных типов (phone/email)
    value: Mapped[str] = mapped_column(String(512), nullable=False, index=True)

    # Агрегированный рейтинг репутации: 0 (чисто) .. 100 (опасно)
    rating: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    reports_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    confirmed_scam: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
