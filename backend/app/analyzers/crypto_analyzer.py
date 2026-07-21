"""Анализатор криптоадресов: детекция BTC/ETH/TRON-кошельков в тексте."""

from __future__ import annotations

import re

from app.analyzers.base import FactorResult

FACTOR = "crypto"

_PATTERNS: dict[str, re.Pattern[str]] = {
    "BTC": re.compile(r"\b(bc1[a-z0-9]{25,90}|[13][a-km-zA-HJ-NP-Z1-9]{25,34})\b"),
    "ETH": re.compile(r"\b0x[a-fA-F0-9]{40}\b"),
    "TRON": re.compile(r"\bT[a-zA-Z0-9]{33}\b"),
}


class CryptoAnalyzer:
    """Наличие криптоадреса повышает риск (частый атрибут скама)."""

    name = FACTOR

    async def analyze(self, payload: str) -> FactorResult:
        found: list[str] = []
        for chain, pattern in _PATTERNS.items():
            for match in pattern.findall(payload):
                found.append(f"{chain}: {match}")

        if not found:
            return FactorResult(factor=FACTOR, score=0.0, confidence=1.0)

        return FactorResult(
            factor=FACTOR,
            score=0.6,
            confidence=0.9,
            evidence=[f"Обнаружен криптоадрес — {f}" for f in found],
            meta={"wallets": found},
        )
