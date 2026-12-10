from aiogram import F, Router
from aiogram.dispatcher.event.bases import SkipHandler
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from keyboards import MENU_BUTTONS, main_menu_kb

router = Router()

HELP = (
    "Всё делается кнопками внизу:\n"
    "➕ Новая задача — создать задачу: название, дни, время напоминания\n"
    "📋 Мои задачи — активные задачи\n"
    "✅ Отметить сегодня — отметить задачу выполненной\n"
    "📊 Прогресс — таблица и списки дат (или напиши «покажи прогресс»)\n"
    "📅 Календарь — календарь выбранной задачи\n"
    "🗑 Удалить — удалить задачу\n"
    "🗓 Моё расписание — план на чётные/нечётные дни с уведомлениями"
)


# Нажатие кнопки меню или команды отменяет начатое создание задачи.
# Первым в списке, потому что остальные обработчики не должны принять кнопку за текст ответа.
@router.message(F.text.in_(MENU_BUTTONS) | F.text.startswith("/"))
async def reset_state(message: Message, state: FSMContext) -> None:
    await state.clear()
    raise SkipHandler


@router.message(CommandStart())
async def start(message: Message) -> None:
    await message.answer(
        "Привет! Я помогаю не забывать ежедневные задачи и показываю твой прогресс.\n\n" + HELP,
        reply_markup=main_menu_kb(),
    )


@router.message(Command("help"))
async def show_help(message: Message) -> None:
    await message.answer(HELP, reply_markup=main_menu_kb())
