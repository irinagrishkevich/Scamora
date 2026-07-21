"""Асинхронный клиент Redis (кэш, rate-limit, blacklist токенов)."""

from __future__ import annotations

import redis.asyncio as aioredis

from app.core.config import get_settings

settings = get_settings()

redis_client: aioredis.Redis = aioredis.Redis(
    host=settings.redis_host,
    port=settings.redis_port,
    db=settings.redis_db,
    decode_responses=True,
)


async def get_redis() -> aioredis.Redis:
    """FastAPI-зависимость: общий пул-клиент Redis."""
    return redis_client
