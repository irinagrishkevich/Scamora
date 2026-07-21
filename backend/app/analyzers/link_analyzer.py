"""Анализатор ссылок: короткие ссылки, punycode, тайпсквоттинг, возраст/SSL."""

from __future__ import annotations

import re
from urllib.parse import urlparse

from app.analyzers.base import FactorResult
from app.integrations.base import WhoisClient

FACTOR = "link"

_URL_RE = re.compile(r"https?://[^\s]+", re.IGNORECASE)
_SHORTENERS = {"bit.ly", "goo.gl", "tinyurl.com", "t.co", "is.gd", "cutt.ly", "clck.ru"}
# Известные бренды для детекции тайпсквоттинга/опечаток
_BRANDS = ["telegram", "google", "apple", "binance", "sberbank", "tinkoff", "paypal"]


class LinkAnalyzer:
    name = FACTOR

    def __init__(self, whois: WhoisClient) -> None:
        self._whois = whois

    async def analyze(self, payload: str) -> FactorResult:
        urls = _URL_RE.findall(payload)
        if not urls:
            return FactorResult(factor=FACTOR, score=0.0, confidence=1.0)

        score = 0.0
        evidence: list[str] = []

        for url in urls:
            host = (urlparse(url).hostname or "").lower()
            if not host:
                continue

            if host in _SHORTENERS:
                score = max(score, 0.5)
                evidence.append(f"Короткая ссылка скрывает адрес: {host}")

            if "xn--" in host:
                score = max(score, 0.7)
                evidence.append(f"Punycode-домен (возможная подмена): {host}")

            typo = self._brand_typo(host)
            if typo:
                score = max(score, 0.8)
                evidence.append(f"Похоже на подделку бренда «{typo}»: {host}")

            info = await self._whois.lookup(host)
            if info.age_days is not None and info.age_days < 30:
                score = max(score, 0.6)
                evidence.append(f"Домен зарегистрирован недавно ({info.age_days} дн.)")
            if info.has_valid_ssl is False:
                score = max(score, 0.5)
                evidence.append("Отсутствует валидный SSL-сертификат")

        return FactorResult(
            factor=FACTOR,
            score=min(1.0, score),
            confidence=0.8,
            evidence=evidence,
            meta={"urls": urls},
        )

    @staticmethod
    def _brand_typo(host: str) -> str | None:
        for brand in _BRANDS:
            if brand in host:
                return None  # точное вхождение бренда не считаем опечаткой
            if _close(host, brand):
                return brand
        return None


def _close(host: str, brand: str) -> bool:
    """Грубая близость: бренд с одной заменой/вставкой присутствует в хосте."""
    core = host.split(".")[0]
    if abs(len(core) - len(brand)) > 2:
        return False
    diffs = sum(1 for a, b in zip(core, brand) if a != b) + abs(len(core) - len(brand))
    return 0 < diffs <= 2
