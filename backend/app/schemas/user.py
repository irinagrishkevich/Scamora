"""Схемы пользователя и подписки."""

from __future__ import annotations

import uuid
from datetime import datetime

from pydantic import EmailStr

from app.models.enums import SubscriptionPlan, UserRole
from app.schemas.common import ORMModel


class SubscriptionOut(ORMModel):
    plan: SubscriptionPlan
    checks_used: int
    checks_limit: int
    expires_at: datetime | None


class UserOut(ORMModel):
    id: uuid.UUID
    email: EmailStr
    full_name: str | None
    telegram_id: int | None
    role: UserRole
    is_active: bool
    created_at: datetime


class UserStats(ORMModel):
    total_checks: int
    high_risk_found: int
    reports_submitted: int
