"""Декларативная база SQLAlchemy и общие миксины.

Все ORM-модели наследуются от `Base`. `UUIDMixin` и `TimestampMixin`
переиспользуются во всех таблицах для единообразия.
"""

from __future__ import annotations

import uuid
from datetime import datetime

from sqlalchemy import DateTime, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.db.types import GUID


class Base(DeclarativeBase):
    """Общий декларативный базовый класс."""


class UUIDMixin:
    """Первичный ключ UUID."""

    id: Mapped[uuid.UUID] = mapped_column(GUID(), primary_key=True, default=uuid.uuid4)


class TimestampMixin:
    """Автоматические временные метки создания и обновления."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
