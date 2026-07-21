# Scamora Backend

FastAPI-ядро: REST API (`/api/v1`), Risk Engine, анализаторы, LLM-абстракция.

## Запуск (dev)

```bash
poetry install
cp ../.env.example .env
poetry run uvicorn app.main:app --reload
```

Swagger: http://localhost:8000/api/v1/docs

## Тесты

```bash
poetry run pytest            # с покрытием ≥80% (см. pyproject.toml)
poetry run ruff check .      # линт
poetry run mypy app          # типы
```

## Структура

См. [../docs/ARCHITECTURE.md](../docs/ARCHITECTURE.md), раздел 3.
