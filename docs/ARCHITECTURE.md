# Scamora — Архитектура системы

> AI-помощник по выявлению мошенников в Telegram. Полноценный SaaS с масштабируемой архитектурой.

## 1. Общая картина (C4 — Context)

```
┌─────────────┐      ┌──────────────┐      ┌─────────────────┐
│   Telegram  │      │   Web (SaaS) │      │  Admin Panel    │
│    Bot      │      │  Next.js     │      │  (Next.js)      │
└──────┬──────┘      └──────┬───────┘      └────────┬────────┘
       │ HTTPS/REST         │ HTTPS/REST            │
       └────────────────────┼───────────────────────┘
                            ▼
                  ┌───────────────────┐
                  │   FastAPI (API)   │  /api/v1, JWT, Swagger
                  │   Backend Core    │
                  └─────────┬─────────┘
          ┌─────────────────┼──────────────────┐
          ▼                 ▼                  ▼
   ┌────────────┐    ┌────────────┐     ┌────────────┐
   │ PostgreSQL │    │   Redis    │     │  Celery    │
   │ (данные)   │    │(cache/rate │     │ (async     │
   │            │    │ limit/    │     │  анализ)   │
   │            │    │ broker)    │     └─────┬──────┘
   └────────────┘    └────────────┘           │
                                              ▼
                                   ┌────────────────────┐
                                   │  LLM Providers      │
                                   │  OpenAI / Anthropic │
                                   │  (через абстракцию) │
                                   └────────────────────┘
```

## 2. Монорепозиторий

```
Scamora/
├── backend/          # FastAPI — ядро, REST API, Risk Engine, анализаторы
├── frontend/         # Next.js — SaaS-кабинет + админ-панель
├── telegram_bot/     # Aiogram 3 — интерфейс бота (тонкий клиент к API)
├── docker/           # Dockerfile'ы, конфиги nginx, скрипты
├── docs/             # Документация, ADR, OpenAPI
├── docker-compose.yml
├── docker-compose.override.yml   # dev
├── .env.example
└── README.md
```

**Ключевой принцип:** Telegram-бот и фронтенд — тонкие клиенты. Вся логика (анализ, Risk Engine, репутация) живёт в backend и доступна через REST API. Это позволяет добавлять новые каналы (WhatsApp, Web-widget, API для партнёров) без дублирования логики.

## 3. Backend — Чистая архитектура (Clean Architecture)

Слои сверху вниз, зависимости направлены внутрь (Dependency Rule):

```
backend/app/
├── main.py                    # Точка входа, сборка приложения
├── core/                      # Инфраструктурное ядро
│   ├── config.py              # Pydantic Settings (env)
│   ├── security.py            # JWT, хеширование, шифрование
│   ├── logging.py             # Структурное логирование
│   └── dependencies.py        # DI-провайдеры (get_db, get_current_user, ...)
├── api/
│   └── v1/                    # Версионирование API
│       ├── router.py          # Агрегатор роутеров
│       └── endpoints/         # auth, users, analysis, reports, reputation, admin
├── schemas/                   # Pydantic DTO (вход/выход API) — контракты
├── models/                    # SQLAlchemy ORM-модели (persistence)
├── repositories/              # Repository Pattern — доступ к данным
│   ├── base.py                # Generic CRUD-репозиторий
│   └── ...                    # user_repo, analysis_repo, report_repo, ...
├── services/                  # Service Layer — бизнес-логика
│   ├── auth_service.py
│   ├── analysis_service.py    # Оркестрация анализа
│   ├── reputation_service.py
│   └── report_service.py
├── analyzers/                 # Стратегии анализа (текст, ссылки, файлы, фото, крипта)
│   ├── base.py                # Protocol/ABC: Analyzer
│   ├── text_analyzer.py
│   ├── link_analyzer.py
│   ├── file_analyzer.py
│   ├── image_analyzer.py
│   └── crypto_analyzer.py
├── risk/                      # Risk Engine — взвешенная агрегация факторов
│   ├── engine.py
│   ├── factors.py             # Определения факторов и весов
│   └── explainer.py           # Человекочитаемое объяснение
├── llm/                       # Абстракция над LLM (легко менять провайдера)
│   ├── base.py                # LLMProvider (Protocol)
│   ├── openai_provider.py
│   ├── anthropic_provider.py
│   ├── factory.py             # Выбор провайдера по конфигу
│   └── prompts/               # Шаблоны промптов (версионируемые)
├── tasks/                     # Celery-задачи (тяжёлый/долгий анализ)
└── db/
    ├── session.py             # Async engine + session factory
    └── base.py                # Declarative base + metadata
```

### Направление зависимостей
`api → services → repositories → models/db`
`services → analyzers → llm` , `services → risk`
Слои `schemas`, `core` — общие. Абстракции (Protocol/ABC) для LLM, Analyzer, Repository позволяют подменять реализации (SOLID: DIP, OCP).

## 4. Ключевые паттерны

| Паттерн | Где | Зачем |
|---|---|---|
| Repository | `repositories/` | Изоляция доступа к данным, тестируемость |
| Service Layer | `services/` | Бизнес-логика вне контроллеров |
| Dependency Injection | FastAPI `Depends` + `core/dependencies.py` | Слабая связанность |
| Strategy | `analyzers/`, `llm/` | Взаимозаменяемые алгоритмы/провайдеры |
| Factory | `llm/factory.py` | Выбор LLM по конфигу без правки кода |
| Unit of Work | async session per request | Транзакционная целостность |

## 5. Risk Engine — модель оценки

Итоговый **Risk Score (0–100)** = взвешенная нормализованная сумма факторов:

| Фактор | Вес (стартовый) | Источник |
|---|---|---|
| AI-анализ текста | 0.30 | LLM (классификация + признаки) |
| Репутация объекта | 0.20 | БД репутации |
| Жалобы сообщества | 0.15 | Community Reports (после модерации) |
| Фишинговые признаки ссылок | 0.15 | Link Analyzer |
| Возраст/SSL домена | 0.08 | WHOIS/DNS |
| Крипто-признаки | 0.07 | Crypto Analyzer |
| Психологическое давление / срочность | 0.05 | LLM-эвристики |

Каждый анализатор возвращает `FactorResult{score: 0..1, confidence, evidence[]}`.
Веса — конфигурируемы (таблица `risk_weights`), что позволяет тюнить движок без деплоя.
`explainer.py` собирает `evidence[]` всех факторов в человекочитаемое объяснение через LLM.

## 6. Асинхронность и производительность

- Быстрые проверки (текст, username, короткие ссылки) — синхронно в запросе.
- Тяжёлые (файлы, изображения+OCR, WHOIS, множественные редиректы) — в **Celery**, бот/фронт получают `pending → done` через polling или webhook. Redis — брокер и backend результатов.
- Кэш повторных проверок (один и тот же URL/хэш файла/кошелёк) в Redis — экономия LLM-токенов и скорость.

## 7. Модель данных (основные сущности)

`users`, `subscriptions`, `analyses` (проверки + результат + risk score),
`analysis_factors`, `reputation_entities` (username/phone/email/wallet/site/company + rating),
`reports` (жалобы + статус модерации + доказательства), `report_evidence`,
`risk_weights`, `audit_logs`.

Детальная ERD — на этапе БД (Alembic-миграции).

## 8. Безопасность

- **Auth:** JWT access (короткий TTL) + refresh (ротация, хранение хэша). Отзыв через Redis-blacklist.
- **Rate limiting:** Redis (sliding window) на пользователя/IP/эндпоинт.
- **Шифрование чувствительных данных** (телефоны, email в репутации) — на уровне приложения (Fernet/AES-GCM), ключ из env/секрет-менеджера.
- **Валидация:** Pydantic на всех входах. ORM (SQLAlchemy) — защита от SQL injection.
- **Audit log** административных и модерационных действий.
- Файлы анализируются в изоляции (без исполнения), APK/ZIP — только статический разбор.

## 9. Наблюдаемость

Структурные JSON-логи, correlation-id на запрос, health/readiness пробы, метрики (Prometheus-ready), Sentry-хук (опц.).

## 10. Тестирование

Pytest + pytest-asyncio, покрытие ≥ 80%. Тестовая БД (testcontainers/SQLite для юнитов), моки LLM-провайдера, фикстуры репозиториев. Слоистость упрощает юнит-тесты сервисов без БД.

## 11. Порядок реализации (этапы)

1. ✅ Архитектура (этот документ)
2. Структура монорепо (каркас папок/файлов, конфиги, .env.example)
3. Docker / Docker Compose (Postgres, Redis, backend, worker, frontend, bot)
4. Backend (core, DI, auth, API v1, LLM-абстракция, анализаторы, Risk Engine)
5. База данных (модели, Alembic-миграции, seed репутации/весов)
6. Telegram Bot (Aiogram 3, команды, обработчики контента)
7. Frontend (Next.js — кабинет, история, репутация, админка)

После каждого этапа — пауза и подтверждение.
