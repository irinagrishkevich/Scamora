"""Контракты внешних сервисов (WHOIS, OCR, проверка файлов).

Реализации-заглушки в `stubs.py` позволяют системе работать без внешних
ключей. Реальные интеграции подключаются позже без изменения вызывающего кода.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from pydantic import BaseModel


class DomainInfo(BaseModel):
    domain: str
    age_days: int | None = None
    has_valid_ssl: bool | None = None
    is_reachable: bool | None = None


class OcrResult(BaseModel):
    text: str = ""
    has_qr: bool = False


class FileScanResult(BaseModel):
    malicious: bool = False
    detections: int = 0
    detail: str = ""


@runtime_checkable
class WhoisClient(Protocol):
    async def lookup(self, domain: str) -> DomainInfo: ...  # pragma: no cover


@runtime_checkable
class OcrClient(Protocol):
    async def extract(self, image_bytes: bytes) -> OcrResult: ...  # pragma: no cover


@runtime_checkable
class FileScanClient(Protocol):
    async def scan(self, file_bytes: bytes, filename: str) -> FileScanResult:
        ...  # pragma: no cover
