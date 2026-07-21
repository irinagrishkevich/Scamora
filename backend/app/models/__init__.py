"""Экспорт всех ORM-моделей.

Импорт здесь регистрирует таблицы в метаданных `Base` — необходимо для
автогенерации миграций Alembic.
"""

from app.db.base import Base
from app.models.analysis import Analysis, AnalysisFactor
from app.models.audit_log import AuditLog
from app.models.report import Report, ReportEvidence
from app.models.reputation import ReputationEntity
from app.models.risk_weight import RiskWeight
from app.models.subscription import Subscription
from app.models.user import User

__all__ = [
    "Base",
    "User",
    "Subscription",
    "Analysis",
    "AnalysisFactor",
    "ReputationEntity",
    "Report",
    "ReportEvidence",
    "RiskWeight",
    "AuditLog",
]
