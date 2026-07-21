"""Эндпоинты личного кабинета: профиль, статистика."""

from __future__ import annotations

from fastapi import APIRouter
from sqlalchemy import func, select

from app.core.dependencies import CurrentUser, DbSession
from app.models.enums import RiskLevel
from app.models.report import Report
from app.repositories.analysis_repo import AnalysisRepository
from app.schemas.user import UserOut, UserStats

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me", response_model=UserOut)
async def get_profile(current_user: CurrentUser) -> UserOut:
    return UserOut.model_validate(current_user)


@router.get("/me/stats", response_model=UserStats)
async def get_stats(current_user: CurrentUser, session: DbSession) -> UserStats:
    analyses = await AnalysisRepository(session).list_for_user(
        current_user.id, limit=1000
    )
    high_risk = sum(
        1 for a in analyses if a.risk_level in (RiskLevel.HIGH, RiskLevel.CRITICAL)
    )
    reports_count = await session.scalar(
        select(func.count()).select_from(Report).where(Report.reporter_id == current_user.id)
    )
    return UserStats(
        total_checks=len(analyses),
        high_risk_found=high_risk,
        reports_submitted=int(reports_count or 0),
    )
