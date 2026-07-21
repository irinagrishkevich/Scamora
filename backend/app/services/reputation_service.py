"""Сервис репутации объектов."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.analyzers.base import FactorResult
from app.models.enums import ObjectType
from app.models.reputation import ReputationEntity
from app.repositories.reputation_repo import ReputationRepository

FACTOR = "reputation"


def _normalize(object_type: ObjectType, value: str) -> str:
    """Нормализация значения для стабильного поиска/дедупликации."""
    v = value.strip()
    if object_type in (ObjectType.EMAIL, ObjectType.USERNAME, ObjectType.SITE):
        v = v.lower().lstrip("@")
    if object_type == ObjectType.PHONE:
        v = "".join(ch for ch in v if ch.isdigit() or ch == "+")
    return v


class ReputationService:
    def __init__(self, session: AsyncSession) -> None:
        self.repo = ReputationRepository(session)

    async def lookup_factor(self, object_type: ObjectType, value: str) -> FactorResult:
        """Фактор риска на основе накопленной репутации объекта."""
        entity = await self.repo.find(object_type, _normalize(object_type, value))
        if entity is None:
            return FactorResult(factor=FACTOR, score=0.0, confidence=0.5)

        score = min(1.0, entity.rating / 100.0)
        evidence: list[str] = []
        if entity.confirmed_scam > 0:
            evidence.append(
                f"Объект отмечен как мошеннический ({entity.confirmed_scam} подтв.)"
            )
        elif entity.reports_count > 0:
            evidence.append(f"На объект есть жалобы ({entity.reports_count})")

        return FactorResult(
            factor=FACTOR, score=score, confidence=0.9, evidence=evidence
        )

    async def get_or_create(
        self, object_type: ObjectType, value: str
    ) -> ReputationEntity:
        norm = _normalize(object_type, value)
        entity = await self.repo.find(object_type, norm)
        if entity is None:
            entity = await self.repo.create(object_type=object_type, value=norm)
        return entity

    async def register_confirmed_scam(
        self, object_type: ObjectType, value: str
    ) -> ReputationEntity:
        """Повысить рейтинг опасности при подтверждённой жалобе."""
        entity = await self.get_or_create(object_type, value)
        entity.confirmed_scam += 1
        entity.reports_count += 1
        entity.rating = min(100.0, entity.rating + 25.0)
        await self.repo.session.flush()
        return entity
