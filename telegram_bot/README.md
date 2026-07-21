# Scamora Telegram Bot

Тонкий клиент на Aiogram 3. Вся логика анализа — в backend, бот только собирает
контент от пользователя и обращается к REST API.

## Запуск (dev)

```bash
poetry install
cp ../.env.example .env      # задайте TELEGRAM_BOT_TOKEN и BACKEND_API_URL
poetry run python -m app.main
```

## Команды

`/start` · `/help` · `/profile` · `/history` · `/report` · `/settings`
(реализуются на этапе 6)
