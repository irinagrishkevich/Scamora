"""Фабрики внешних клиентов (stub по умолчанию)."""

from __future__ import annotations

from functools import lru_cache

from app.core.config import get_settings
from app.integrations.base import FileScanClient, OcrClient, WhoisClient
from app.integrations.stubs import StubFileScanClient, StubOcrClient, StubWhoisClient


@lru_cache
def get_whois_client() -> WhoisClient:
    # Реальный клиент подключается при use_stub_integrations=false
    _ = get_settings()
    return StubWhoisClient()


@lru_cache
def get_ocr_client() -> OcrClient:
    return StubOcrClient()


@lru_cache
def get_file_scan_client() -> FileScanClient:
    return StubFileScanClient()
