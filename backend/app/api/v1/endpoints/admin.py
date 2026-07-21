"""Админ-панель: пользователи, модерация жалоб, аналитика."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, Query
from sqlalchemy import func, select

from app.core.dependencies import AdminUser, DbSession
from app.models.analysis import Analysis
from app.models.report import Report
from app.models.user import User
from app.repositories.user_repo import UserRepository
from app.schemas.report import ModerationRequest, ReportOut
from app.schemas.user import UserOut
from app.services.report_service import ReportService

router = APIRouter(prefix="/admin", tags=["admin"], dependencies=[])


@router.get("/users", response_model=list[UserOut])
async def list_users(
    admin: AdminUser,
    session: DbSession,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> list[UserOut]:
    users = await UserRepository(session).list(limit=limit, offset=offset)
    return [UserOut.model_validate(u) for u in users]


@router.get("/reports/pending", response_model=list[ReportOut])
async def pending_reports(
    admin: AdminUser,
    session: DbSession,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
) -> list[ReportOut]:
    reports = await ReportService(session).list_pending(limit=limit, offset=offset)
    return [ReportOut.model_validate(r) for r in reports]


@router.post("/reports/{report_id}/moderate", response_model=ReportOut)
async def moderate_report(
    report_id: uuid.UUID,
    decision: ModerationRequest,
    admin: AdminUser,
    session: DbSession,
) -> ReportOut:
    report = await ReportService(session).moderate(admin, report_id, decision)
    return ReportOut.model_validate(report)


@router.get("/analytics")
async def analytics(admin: AdminUser, session: DbSession) -> dict[str, int]:
    total_users = await session.scalar(select(func.count()).select_from(User))
    total_analyses = await session.scalar(select(func.count()).select_from(Analysis))
    total_reports = await session.scalar(select(func.count()).select_from(Report))
    return {
        "total_users": int(total_users or 0),
        "total_analyses": int(total_analyses or 0),
        "total_reports": int(total_reports or 0),
    }
