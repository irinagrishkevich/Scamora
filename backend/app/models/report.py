"""Community Reports — жалобы пользователей и доказательства."""

from __future__ import annotations

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base, TimestampMixin, UUIDMixin
from app.db.types import GUID
from app.models.enums import ObjectType, ReportStatus

if TYPE_CHECKING:
    from app.models.user import User


class Report(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "reports"

    reporter_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    object_type: Mapped[ObjectType] = mapped_column(
        Enum(ObjectType, native_enum=False, length=16), nullable=False
    )
    object_value: Mapped[str] = mapped_column(String(512), nullable=False, index=True)
    comment: Mapped[str] = mapped_column(Text, nullable=False)

    status: Mapped[ReportStatus] = mapped_column(
        Enum(ReportStatus, native_enum=False, length=16),
        default=ReportStatus.PENDING,
        nullable=False,
        index=True,
    )
    moderator_note: Mapped[str | None] = mapped_column(String(500), nullable=True)

    reporter: Mapped[User] = relationship(back_populates="reports")
    evidence: Mapped[list[ReportEvidence]] = relationship(
        back_populates="report", cascade="all, delete-orphan"
    )


class ReportEvidence(Base, UUIDMixin, TimestampMixin):
    __tablename__ = "report_evidence"

    report_id: Mapped[uuid.UUID] = mapped_column(
        GUID(), ForeignKey("reports.id", ondelete="CASCADE"), index=True
    )
    # Тип доказательства: url | image | text
    kind: Mapped[str] = mapped_column(String(32), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)

    report: Mapped[Report] = relationship(back_populates="evidence")
