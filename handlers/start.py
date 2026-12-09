from aiogram import Router
from aiogram.filters import Command, CommandStart
from aiogram.types import Message

router = Router()

HELP = (
    "Команды:\n"
    "/add — создать задачу\n"
    "/tasks — активные задачи\n"
    "/done — отметить задачу выполненной за сегодня\n"
    "/progress — отчёт по прогрессу (или напиши «покажи прогресс»)\n"
    "/calendar — календарь задачи\n"
    "/delete — удалить задачу\n"
    "/help — эта справка\n\n"
    "Пример: /add Уроки английского | 30 | 12:00"
)


@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer("Привет! Я помогаю не забывать ежедневные задачи и показываю твой прогресс.\n\n" + HELP)


@router.message(Command("help"))
async def show_help(message: Message) -> None:
    await message.answer(HELP)