"""Публичный просмотр репутации объектов."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.core.dependencies import CurrentUser, DbSession
from app.models.enums import ObjectType
from app.repositories.reputation_repo import ReputationRepository
from app.schemas.reputation import ReputationOut
from app.services.reputation_service import _normalize

router = APIRouter(prefix="/reputation", tags=["reputation"])


@router.get("/{object_type}/{value}", response_model=ReputationOut)
async def get_reputation(
    object_type: ObjectType,
    value: str,
    current_user: CurrentUser,
    session: DbSession,
) -> ReputationOut:
    entity = await ReputationRepository(session).find(
        object_type, _normalize(object_type, value)
    )
    if entity is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Объект не найден в базе репутации",
        )
    return ReputationOut.model_validate(entity)
