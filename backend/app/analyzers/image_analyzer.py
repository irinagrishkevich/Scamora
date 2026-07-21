"""Анализатор изображений: OCR + признаки (QR, текст скамерских скриншотов)."""

from __future__ import annotations

from pydantic import BaseModel

from app.analyzers.base import FactorResult
from app.integrations.base import OcrClient

FACTOR = "image"


class ImagePayload(BaseModel):
    content: bytes


class ImageAnalyzer:
    """Извлекает текст/QR из изображения. Дальнейший разбор текста —
    задача текстового анализатора (оркеструется сервисом)."""

    name = FACTOR

    def __init__(self, ocr: OcrClient) -> None:
        self._ocr = ocr

    async def analyze(self, payload: ImagePayload) -> FactorResult:
        result = await self._ocr.extract(payload.content)

        evidence: list[str] = []
        score = 0.0
        if result.has_qr:
            score = 0.4
            evidence.append("На изображении обнаружен QR-код")

        return FactorResult(
            factor=FACTOR,
            score=score,
            confidence=0.6,
            evidence=evidence,
            meta={"ocr_text": result.text, "has_qr": result.has_qr},
        )
