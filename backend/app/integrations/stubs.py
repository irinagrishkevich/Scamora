"""Заглушки внешних сервисов — детерминированные, без сети."""

from __future__ import annotations

from app.integrations.base import DomainInfo, FileScanResult, OcrResult


class StubWhoisClient:
    """Грубая эвристика возраста/SSL домена без реального WHOIS."""

    async def lookup(self, domain: str) -> DomainInfo:
        # Эвристика: очень длинные/дефисные домены считаем «молодыми»
        suspicious = domain.count("-") >= 2 or len(domain) > 30
        return DomainInfo(
            domain=domain,
            age_days=15 if suspicious else 900,
            has_valid_ssl=not suspicious,
            is_reachable=True,
        )


class StubOcrClient:
    async def extract(self, image_bytes: bytes) -> OcrResult:
        return OcrResult(text="", has_qr=False)


class StubFileScanClient:
    async def scan(self, file_bytes: bytes, filename: str) -> FileScanResult:
        risky = filename.lower().endswith((".apk", ".exe", ".scr", ".js"))
        return FileScanResult(
            malicious=risky,
            detections=3 if risky else 0,
            detail="Потенциально исполняемый файл" if risky else "",
        )
