"""Сервис жалоб сообщества и модерации."""

from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.audit_log import AuditLog
from app.models.enums import ReportStatus
from app.models.report import Report, ReportEvidence
from app.models.user import User
from app.repositories.report_repo import ReportRepository
from app.schemas.report import ModerationRequest, ReportCreate
from app.services.reputation_service import ReputationService


class ReportService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = ReportRepository(session)
        self.reputation = ReputationService(session)

    async def submit(self, reporter: User, data: ReportCreate) -> Report:
        report = await self.repo.create(
            reporter_id=reporter.id,
            object_type=data.object_type,
            object_value=data.object_value.strip(),
            comment=data.comment,
            status=ReportStatus.PENDING,
        )
        for ev in data.evidence:
            self.session.add(
                ReportEvidence(report_id=report.id, kind=ev.kind, content=ev.content)
            )
        await self.session.flush()
        # Явно подгружаем связь, чтобы сериализация не вызывала ленивую загрузку
        await self.session.refresh(report, attribute_names=["evidence"])
        return report

    async def list_pending(self, *, limit: int = 50, offset: int = 0) -> list[Report]:
        return await self.repo.list_by_status(
            ReportStatus.PENDING, limit=limit, offset=offset
        )

    async def moderate(
        self, moderator: User, report_id: uuid.UUID, decision: ModerationRequest
    ) -> Report:
        report = await self.repo.get(report_id)
        if report is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Жалоба не найдена"
            )
        if report.status != ReportStatus.PENDING:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT, detail="Жалоба уже обработана"
            )
        if decision.status not in (ReportStatus.APPROVED, ReportStatus.REJECTED):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Недопустимый статус модерации",
            )

        report.status = decision.status
        report.moderator_note = decision.moderator_note

        # При одобрении — повышаем репутационный риск объекта
        if decision.status == ReportStatus.APPROVED:
            await self.reputation.register_confirmed_scam(
                report.object_type, report.object_value
            )

        self.session.add(
            AuditLog(
                actor_id=moderator.id,
                action=f"report_{decision.status.value}",
                target=str(report.id),
                meta={"object_value": report.object_value},
            )
        )
        await self.session.flush()
        await self.session.refresh(report, attribute_names=["evidence"])
        return report
