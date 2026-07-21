"""Определения факторов риска и их весов по умолчанию.

Веса в проде хранятся в таблице `risk_weights` и могут тюниться без деплоя;
здесь — дефолты (fallback и сид). Сумма весов ≈ 1.0.
"""

from __future__ import annotations

# factor -> (weight, human-readable description)
DEFAULT_WEIGHTS: dict[str, float] = {
    "text_ai": 0.30,  # AI-анализ текста
    "reputation": 0.20,  # репутация объекта в БД
    "community": 0.15,  # жалобы сообщества
    "link": 0.15,  # подозрительные ссылки / домен / SSL
    "crypto": 0.10,  # наличие криптоадресов
    "file": 0.05,  # вредоносные файлы
    "image": 0.05,  # признаки на изображении
}

FACTOR_DESCRIPTIONS: dict[str, str] = {
    "text_ai": "AI-анализ текста сообщения",
    "reputation": "Репутация объекта по базе Scamora",
    "community": "Жалобы сообщества (после модерации)",
    "link": "Подозрительные ссылки, домен и SSL",
    "crypto": "Наличие криптоадресов",
    "file": "Проверка вложенных файлов",
    "image": "Анализ изображения (OCR, QR)",
}
