"""Агрегатор роутеров API v1."""

from fastapi import APIRouter

from app.api.v1.endpoints import admin, analysis, auth, reports, reputation, users

api_router = APIRouter()


@api_router.get("/health", tags=["system"])
async def health() -> dict[str, str]:
    """Liveness-проба сервиса."""
    return {"status": "ok"}


api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(analysis.router)
api_router.include_router(reports.router)
api_router.include_router(reputation.router)
api_router.include_router(admin.router)
