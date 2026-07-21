"""Схемы жалоб (Community Reports)."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import BaseModel, Field

from app.models.enums import ObjectType, ReportStatus
from app.schemas.common import ORMModel


class EvidenceIn(BaseModel):
    kind: str = Field(pattern="^(url|image|text)$")
    content: str = Field(min_length=1, max_length=2000)


class ReportCreate(BaseModel):
    object_type: ObjectType
    object_value: str = Field(min_length=1, max_length=512)
    comment: str = Field(min_length=3, max_length=5000)
    evidence: list[EvidenceIn] = Field(default_factory=list, max_length=10)


class EvidenceOut(ORMModel):
    kind: str
    content: str


class ReportOut(ORMModel):
    id: uuid.UUID
    object_type: ObjectType
    object_value: str
    comment: str
    status: ReportStatus
    created_at: datetime
    evidence: list[EvidenceOut] = []


class ModerationRequest(BaseModel):
    status: ReportStatus
    moderator_note: str | None = Field(default=None, max_length=500)
