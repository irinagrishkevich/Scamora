"""Репозиторий жалоб (Community Reports)."""

from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.models.enums import ReportStatus
from app.models.report import Report
from app.repositories.base import BaseRepository


class ReportRepository(BaseRepository[Report]):
    model = Report

    async def list_by_status(
        self, status: ReportStatus, *, limit: int = 50, offset: int = 0
    ) -> list[Report]:
        stmt = (
            select(Report)
            .where(Report.status == status)
            .options(selectinload(Report.evidence))
            .order_by(Report.created_at.desc())
            .limit(limit)
            .offset(offset)
        )
        result = await self.session.execute(stmt)
        return list(result.scalars().all())

    async def count_approved_for_object(self, object_value: str) -> int:
        stmt = select(Report).where(
            Report.object_value == object_value,
            Report.status == ReportStatus.APPROVED,
        )
        result = await self.session.execute(stmt)
        return len(list(result.scalars().all()))
