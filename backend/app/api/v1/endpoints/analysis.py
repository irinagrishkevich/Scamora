"""Эндпоинты проверки объектов и истории."""

from __future__ import annotations

import uuid

from fastapi import APIRouter, HTTPException, Query, status

from app.core.dependencies import CurrentUser, DbSession
from app.repositories.analysis_repo import AnalysisRepository
from app.schemas.analysis import AnalysisDetailOut, AnalysisOut, AnalyzeRequest
from app.services.analysis_service import AnalysisService

router = APIRouter(prefix="/analysis", tags=["analysis"])


@router.post("", response_model=AnalysisDetailOut, status_code=status.HTTP_201_CREATED)
async def create_analysis(
    request: AnalyzeRequest, current_user: CurrentUser, session: DbSession
) -> AnalysisDetailOut:
    """Проверить объект и получить Risk Score с объяснением."""
    analysis = await AnalysisService(session).analyze(current_user, request)
    detail = await AnalysisRepository(session).get_with_factors(analysis.id)
    return AnalysisDetailOut.model_validate(detail)


@router.get("", response_model=list[AnalysisOut])
async def list_history(
    current_user: CurrentUser,
    session: DbSession,
    limit: int = Query(50, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> list[AnalysisOut]:
    items = await AnalysisRepository(session).list_for_user(
        current_user.id, limit=limit, offset=offset
    )
    return [AnalysisOut.model_validate(i) for i in items]


@router.get("/{analysis_id}", response_model=AnalysisDetailOut)
async def get_analysis(
    analysis_id: uuid.UUID, current_user: CurrentUser, session: DbSession
) -> AnalysisDetailOut:
    analysis = await AnalysisRepository(session).get_with_factors(analysis_id)
    if analysis is None or analysis.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Проверка не найдена"
        )
    return AnalysisDetailOut.model_validate(analysis)
