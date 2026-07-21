"""Оркестрация анализа: запуск анализаторов, Risk Engine, объяснение, запись."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.analyzers.base import FactorResult
from app.analyzers.crypto_analyzer import CryptoAnalyzer
from app.analyzers.link_analyzer import LinkAnalyzer
from app.analyzers.text_analyzer import TextAnalyzer
from app.integrations.factory import get_whois_client
from app.llm.factory import get_llm_provider
from app.models.analysis import Analysis, AnalysisFactor
from app.models.enums import AnalysisStatus, ObjectType, ScamCategory
from app.models.user import User
from app.repositories.analysis_repo import AnalysisRepository
from app.repositories.report_repo import ReportRepository
from app.risk.engine import RiskAssessment, RiskEngine
from app.risk.explainer import RiskExplainer
from app.schemas.analysis import AnalyzeRequest
from app.services.reputation_service import ReputationService

# Типы, для которых репутация ищется по самому значению объекта
_REPUTATION_TYPES = {
    ObjectType.USERNAME,
    ObjectType.PHONE,
    ObjectType.EMAIL,
    ObjectType.WALLET,
    ObjectType.SITE,
    ObjectType.COMPANY,
}


class AnalysisService:
    """Собирает факторы риска из разных анализаторов и агрегирует их."""

    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.repo = AnalysisRepository(session)
        self.reports = ReportRepository(session)
        self.reputation = ReputationService(session)

        llm = get_llm_provider()
        self._text = TextAnalyzer(llm)
        self._link = LinkAnalyzer(get_whois_client())
        self._crypto = CryptoAnalyzer()
        self._engine = RiskEngine()
        self._explainer = RiskExplainer(llm)

    async def analyze(self, user: User, request: AnalyzeRequest) -> Analysis:
        content = request.content
        factors: list[FactorResult] = []
        category = ScamCategory.UNKNOWN

        # 1. Текстовый AI-анализ (для текстовых и большинства объектов)
        text_result = await self._text.analyze(content)
        factors.append(text_result)
        category = ScamCategory(text_result.meta.get("category", "unknown"))

        # 2. Ссылки и криптоадреса — извлекаются из содержимого
        factors.append(await self._link.analyze(content))
        factors.append(await self._crypto.analyze(content))

        # 3. Репутация объекта
        if request.object_type in _REPUTATION_TYPES:
            factors.append(
                await self.reputation.lookup_factor(request.object_type, content)
            )

        # 4. Жалобы сообщества
        factors.append(await self._community_factor(content))

        # 5. Агрегация и объяснение
        assessment = self._engine.evaluate(factors)
        explanation = await self._explainer.explain(assessment, category)

        return await self._persist(user, request, assessment, category, explanation)

    async def _community_factor(self, value: str) -> FactorResult:
        count = await self.reports.count_approved_for_object(value.strip().lower())
        if count == 0:
            return FactorResult(factor="community", score=0.0, confidence=0.6)
        return FactorResult(
            factor="community",
            score=min(1.0, count / 3.0),
            confidence=0.8,
            evidence=[f"Подтверждённых жалоб сообщества: {count}"],
        )

    async def _persist(
        self,
        user: User,
        request: AnalyzeRequest,
        assessment: RiskAssessment,
        category: ScamCategory,
        explanation: str,
    ) -> Analysis:
        analysis = await self.repo.create(
            user_id=user.id,
            object_type=request.object_type,
            raw_input=request.content,
            status=AnalysisStatus.DONE,
            risk_score=assessment.risk_score,
            risk_level=assessment.risk_level,
            scam_category=category,
            explanation=explanation,
        )
        for f in assessment.factors:
            self.session.add(
                AnalysisFactor(
                    analysis_id=analysis.id,
                    factor=f.factor,
                    score=f.score,
                    weight=f.weight,
                    confidence=f.confidence,
                    evidence=f.evidence,
                )
            )
        await self.session.flush()
        await self.session.refresh(analysis)
        return analysis
