"""Анализатор файлов: делегирует сканирование клиенту проверки файлов."""

from __future__ import annotations

from pydantic import BaseModel

from app.analyzers.base import FactorResult
from app.integrations.base import FileScanClient

FACTOR = "file"


class FilePayload(BaseModel):
    filename: str
    content: bytes


class FileAnalyzer:
    name = FACTOR

    def __init__(self, scanner: FileScanClient) -> None:
        self._scanner = scanner

    async def analyze(self, payload: FilePayload) -> FactorResult:
        result = await self._scanner.scan(payload.content, payload.filename)

        if not result.malicious:
            return FactorResult(factor=FACTOR, score=0.0, confidence=0.7)

        return FactorResult(
            factor=FACTOR,
            score=0.85,
            confidence=0.85,
            evidence=[result.detail or "Файл помечен как потенциально опасный"],
            meta={"detections": result.detections, "filename": payload.filename},
        )
