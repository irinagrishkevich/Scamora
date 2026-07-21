"""Точка входа Telegram-бота (Aiogram 3).

Каркас: поднимает Dispatcher и Bot, регистрирует роутеры.
Хендлеры команд и обработка контента добавляются на этапе 6.
"""

import asyncio
import logging

from aiogram import Bot, Dispatcher

from app.config import get_bot_settings


async def main() -> None:
    settings = get_bot_settings()
    logging.basicConfig(level=settings.log_level)

    if not settings.telegram_bot_token:
        raise RuntimeError("TELEGRAM_BOT_TOKEN не задан")

    bot = Bot(token=settings.telegram_bot_token)
    dp = Dispatcher()

    # Роутеры (handlers) подключаются на этапе 6:
    # from app.handlers import commands, content
    # dp.include_routers(commands.router, content.router)

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
