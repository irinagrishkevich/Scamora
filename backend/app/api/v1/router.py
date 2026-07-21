"""Агрегатор роутеров API v1.

Реальные эндпоинты (auth, users, analysis, reports, reputation, admin)
подключаются на этапе 4. Пока — только health-проверка.
"""

from fastapi import APIRouter

api_router = APIRouter()


@api_router.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    """Liveness-проба сервиса."""
    return {"status": "ok"}
