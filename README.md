# 🛡️ Scamora

**AI-помощник по выявлению мошенников в Telegram.** Пользователь пересылает боту сообщение, ссылку, файл, фото, username или криптоадрес — Scamora анализирует объект и возвращает **Risk Score (0–100)** с человекочитаемым объяснением, почему объект подозрителен.

> Это не просто Telegram-бот, а полноценный SaaS с масштабируемой архитектурой: единое ядро (FastAPI) + тонкие клиенты (Telegram-бот, веб-кабинет, админ-панель).

## Возможности

- 🔍 Анализ текста, ссылок, файлов, изображений (OCR), username, телефонов, email и криптокошельков
- 🧠 Классификация типа мошенничества (романтический, инвестиционный, фишинг, крипта, поддельная поддержка и др.)
- 📊 **Risk Engine** — взвешенная оценка из нескольких факторов с настраиваемыми весами
- 🗣️ Объяснение на человеческом языке (не «Risk = 94», а почему)
- 👥 Community Reports — жалобы с модерацией и доказательствами
- ⭐ Репутация объектов (username / телефон / email / кошелёк / сайт / компания)
- 🕓 История проверок, личный кабинет, подписки
- 🛠️ Админ-панель: модерация, пользователи, логи, аналитика, тарифы

## Стек

| Слой | Технологии |
|---|---|
| Backend | FastAPI · Python 3.12 · SQLAlchemy · Alembic · Celery · Pydantic · JWT |
| Хранилища | PostgreSQL · Redis |
| Frontend | Next.js · TypeScript · TailwindCSS · Shadcn UI |
| Bot | Aiogram 3 |
| AI | OpenAI / Anthropic (сменный провайдер через абстракцию) |
| Инфра | Docker · Docker Compose |

## Структура монорепозитория

```
Scamora/
├── backend/        # FastAPI — ядро, REST API, Risk Engine, анализаторы
├── frontend/       # Next.js — SaaS-кабинет + админ-панель
├── telegram_bot/   # Aiogram 3 — интерфейс бота (тонкий клиент)
├── docker/         # Dockerfile'ы, nginx, скрипты
├── docs/           # Документация, ADR, OpenAPI
├── docker-compose.yml
└── .env.example
```

Подробности — в [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Быстрый старт (Docker)

```bash
git clone https://github.com/irinagrishkevich/Scamora.git
cd Scamora
cp .env.example .env          # заполните секреты
docker compose up --build
```

После запуска:
- API + Swagger: http://localhost:8000/api/v1/docs
- Frontend: http://localhost:3000
- Telegram-бот: подключается автоматически при заданном `TELEGRAM_BOT_TOKEN`

## Разработка

```bash
# Backend (Poetry)
cd backend && poetry install && poetry run uvicorn app.main:app --reload

# Frontend
cd frontend && npm install && npm run dev

# Тесты (≥80% покрытия)
cd backend && poetry run pytest --cov=app --cov-report=term-missing
```

## Статус реализации

- [x] Этап 1 — Архитектура
- [x] Этап 2 — Структура монорепо
- [x] Этап 3 — Docker / Docker Compose
- [ ] Этап 4 — Backend (core, auth, API v1, LLM, анализаторы, Risk Engine)
- [ ] Этап 5 — База данных (модели, миграции)
- [ ] Этап 6 — Telegram Bot
- [ ] Этап 7 — Frontend

## Лицензия

Проприетарный проект. Все права защищены.
