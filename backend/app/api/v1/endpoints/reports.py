"""Эндпоинты жалоб сообщества."""

from __future__ import annotations

from fastapi import APIRouter, status

from app.core.dependencies import CurrentUser, DbSession
from app.schemas.report import ReportCreate, ReportOut
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["reports"])


@router.post("", response_model=ReportOut, status_code=status.HTTP_201_CREATED)
async def submit_report(
    data: ReportCreate, current_user: CurrentUser, session: DbSession
) -> ReportOut:
    report = await ReportService(session).submit(current_user, data)
    return ReportOut.model_validate(report)
