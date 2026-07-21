"""Точка входа FastAPI-приложения Scamora.

Сборка приложения: CORS, роутеры, метаданные OpenAPI/Swagger.
Бизнес-логика подключается на последующих этапах.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import get_settings
from app.core.logging import configure_logging
from app.core.rate_limit import RateLimitMiddleware

settings = get_settings()


def create_app() -> FastAPI:
    """Фабрика приложения (упрощает тестирование и переиспользование)."""
    configure_logging()

    app = FastAPI(
        title=settings.project_name,
        version="0.1.0",
        docs_url=f"{settings.api_v1_prefix}/docs",
        openapi_url=f"{settings.api_v1_prefix}/openapi.json",
    )

    app.add_middleware(RateLimitMiddleware)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(api_router, prefix=settings.api_v1_prefix)
    return app


app = create_app()
