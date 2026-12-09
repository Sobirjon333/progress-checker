import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

import database
from config import BOT_TOKEN
from handlers import get_router
from scheduler import start_scheduler


async def main() -> None:
    logging.basicConfig(level=logging.INFO)
    database.init_db()
    bot = Bot(BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
    dp = Dispatcher()
    dp.include_router(get_router())
    start_scheduler(bot)  
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())