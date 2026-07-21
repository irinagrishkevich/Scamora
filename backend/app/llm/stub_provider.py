"""Заглушка LLM-провайдера для локальной работы без внешних ключей.

Возвращает детерминированный ответ на основе простых эвристик, чтобы весь
пайплайн анализа работал офлайн (и в тестах). Реальные провайдеры —
`AnthropicProvider` / `OpenAIProvider`.
"""

from __future__ import annotations

import json

from app.llm.base import LLMMessage

# Ключевые слова -> категория (грубая эвристика только для stub-режима)
_KEYWORDS: dict[str, list[str]] = {
    "investment": ["инвест", "доход", "прибыл", "гаранти", "вложи", "profit"],
    "crypto": ["крипт", "bitcoin", "btc", "usdt", "кошел", "wallet"],
    "romance": ["любл", "отношени", "встрет", "одинок"],
    "job": ["ваканси", "работ", "подработ", "заработок на дому"],
    "phishing": ["парол", "логин", "подтверди", "верифи", "аккаунт заблок"],
    "lottery": ["выигр", "приз", "розыгрыш", "лотере"],
    "fake_support": ["поддержк", "служба", "техподдержк"],
    "advance_fee": ["предоплат", "комисси", "оплати заранее", "перевед"],
}

_PRESSURE = ["срочно", "прямо сейчас", "только сегодня", "успей", "ограничен"]


class StubLLMProvider:
    """Детерминированная заглушка. Реализует протокол `LLMProvider`."""

    model = "stub"

    async def complete(
        self, messages: list[LLMMessage], *, temperature: float = 0.0
    ) -> str:
        user_text = " ".join(m.content for m in messages if m.role == "user").lower()

        # Ветка объяснения — возвращаем связный текст
        if any("составь объяснение" in m.content.lower() for m in messages):
            return (
                "Обнаружены признаки, характерные для мошеннических сообщений: "
                "давление по времени и/или обещания выгоды. Рекомендуем не переводить "
                "деньги и не передавать личные данные."
            )

        category = "unknown"
        signals: list[str] = []
        score = 0.1

        for cat, words in _KEYWORDS.items():
            if any(w in user_text for w in words):
                category = cat
                score = max(score, 0.7)
                signals.append(f"Признаки категории «{cat}»")
                break

        if any(p in user_text for p in _PRESSURE):
            score = min(1.0, score + 0.2)
            signals.append("Психологическое давление по времени")

        return json.dumps(
            {
                "category": category,
                "score": round(score, 2),
                "confidence": 0.6,
                "signals": signals or ["Явных признаков не обнаружено"],
            },
            ensure_ascii=False,
        )
