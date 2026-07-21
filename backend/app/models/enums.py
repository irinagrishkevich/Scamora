"""Перечисления домена, используемые в моделях и схемах."""

from __future__ import annotations

import enum


class UserRole(str, enum.Enum):
    USER = "user"
    ADMIN = "admin"


class SubscriptionPlan(str, enum.Enum):
    FREE = "free"
    PRO = "pro"
    BUSINESS = "business"


class AnalysisStatus(str, enum.Enum):
    PENDING = "pending"
    DONE = "done"
    FAILED = "failed"


class ObjectType(str, enum.Enum):
    """Тип проверяемого / репутационного объекта."""

    TEXT = "text"
    LINK = "link"
    FILE = "file"
    IMAGE = "image"
    USERNAME = "username"
    PHONE = "phone"
    EMAIL = "email"
    WALLET = "wallet"
    SITE = "site"
    COMPANY = "company"


class RiskLevel(str, enum.Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ScamCategory(str, enum.Enum):
    """Категории мошенничества, определяемые AI-анализом текста."""

    ROMANCE = "romance"
    INVESTMENT = "investment"
    JOB = "job"
    PHISHING = "phishing"
    CRYPTO = "crypto"
    LOTTERY = "lottery"
    FAKE_SUPPORT = "fake_support"
    BLACKMAIL = "blackmail"
    FAKE_SHOP = "fake_shop"
    ADVANCE_FEE = "advance_fee"
    UNKNOWN = "unknown"


class ReportStatus(str, enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
