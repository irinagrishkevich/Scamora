"""Репозиторий репутации объектов."""

from __future__ import annotations

from sqlalchemy import select

from app.models.enums import ObjectType
from app.models.reputation import ReputationEntity
from app.repositories.base import BaseRepository


class ReputationRepository(BaseRepository[ReputationEntity]):
    model = ReputationEntity

    async def find(self, object_type: ObjectType, value: str) -> ReputationEntity | None:
        stmt = select(ReputationEntity).where(
            ReputationEntity.object_type == object_type,
            ReputationEntity.value == value,
        )
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
