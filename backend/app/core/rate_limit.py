"""Rate limiting на Redis (окно 60 секунд, лимит из конфигурации)."""

from __future__ import annotations

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.types import ASGIApp

from app.core.config import get_settings
from app.core.redis import redis_client

_WINDOW_SECONDS = 60


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Ограничение частоты запросов по клиенту (IP) в скользящем окне 60с.

    Использует атомарный INCR + EXPIRE. При недоступности Redis запрос
    пропускается (fail-open), чтобы не ронять сервис из-за инфраструктуры.
    """

    def __init__(self, app: ASGIApp) -> None:
        super().__init__(app)
        self._limit = get_settings().rate_limit_per_minute

    async def dispatch(self, request: Request, call_next) -> Response:  # type: ignore[no-untyped-def]
        # Health-проба не лимитируется
        if request.url.path.endswith("/health"):
            return await call_next(request)

        client_ip = request.client.host if request.client else "anonymous"
        key = f"ratelimit:{client_ip}:{request.url.path}"

        try:
            current = await redis_client.incr(key)
            if current == 1:
                await redis_client.expire(key, _WINDOW_SECONDS)
            if current > self._limit:
                ttl = await redis_client.ttl(key)
                return JSONResponse(
                    status_code=429,
                    content={"detail": "Слишком много запросов. Попробуйте позже."},
                    headers={"Retry-After": str(max(ttl, 1))},
                )
        except Exception:  # noqa: BLE001 - fail-open при сбое Redis
            return await call_next(request)

        return await call_next(request)
