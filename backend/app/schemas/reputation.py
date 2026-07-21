"""Схемы репутации."""

from __future__ import annotations

import uuid
from datetime import datetime

from app.models.enums import ObjectType
from app.schemas.common import ORMModel


class ReputationOut(ORMModel):
    id: uuid.UUID
    object_type: ObjectType
    value: str
    rating: float
    reports_count: int
    confirmed_scam: int
    updated_at: datetime
