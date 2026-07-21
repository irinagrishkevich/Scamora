"""Портируемые типы БД: UUID и JSON.

В PostgreSQL используются нативные типы (UUID, JSONB), в остальных диалектах
(например SQLite для тестов) — совместимые аналоги. Это делает модели
переносимыми и тестируемыми без поднятия PostgreSQL.
"""

from __future__ import annotations

import uuid
from typing import Any

from sqlalchemy import CHAR, JSON, TypeDecorator
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.dialects.postgresql import UUID as PgUUID
from sqlalchemy.engine import Dialect


class GUID(TypeDecorator[uuid.UUID]):
    """UUID-тип: PgUUID в PostgreSQL, CHAR(36) в остальных диалектах."""

    impl = CHAR
    cache_ok = True

    def load_dialect_impl(self, dialect: Dialect) -> Any:
        if dialect.name == "postgresql":
            return dialect.type_descriptor(PgUUID(as_uuid=True))
        return dialect.type_descriptor(CHAR(36))

    def process_bind_param(self, value: Any, dialect: Dialect) -> Any:
        if value is None:
            return None
        if dialect.name == "postgresql":
            return value if isinstance(value, uuid.UUID) else uuid.UUID(str(value))
        return str(value)

    def process_result_value(self, value: Any, dialect: Dialect) -> uuid.UUID | None:
        if value is None:
            return None
        return value if isinstance(value, uuid.UUID) else uuid.UUID(str(value))


# JSONB в PostgreSQL, обычный JSON в остальных диалектах.
JSONVariant = JSON().with_variant(JSONB(), "postgresql")
