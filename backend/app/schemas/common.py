"""Общие схемы."""

from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    """Базовая схема ответа, читающая ORM-объекты."""

    model_config = ConfigDict(from_attributes=True)


class Message(BaseModel):
    detail: str
