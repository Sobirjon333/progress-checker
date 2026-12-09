from html import escape

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

import database
from keyboards import CALENDAR, tasks_kb
from utils import calc_stats, calendar_text, callback_id, fmt

router = Router()


@router.message(Command("calendar"))
@router.message(F.text == CALENDAR)
async def choose_task(message: Message) -> None:
    tasks = database.get_tasks(message.chat.id)
    if not tasks:
        await message.answer("Задач пока нет. Нажми «➕ Новая задача».")
        return
    await message.answer("Календарь какой задачи показать?", reply_markup=tasks_kb(tasks, "cal"))


@router.callback_query(F.data.startswith("cal:"))
async def show_calendar(call: CallbackQuery) -> None:
    task = database.get_task(callback_id(call.data), call.message.chat.id)
    if task is None:
        await call.answer("Задача не найдена", show_alert=True)
        return
    marks = database.get_marks(task.id)
    stats = calc_stats(task, marks)
    await call.message.answer(
        f"<b>{escape(task.title)}</b>\n"
        f"<pre>{calendar_text(task, marks)}</pre>\n"
        f"✅ {len(stats.done_days)} · ❌ {len(stats.missed_days)} · ⬜ {stats.left}\n"
        f"До завершения: {stats.days_to_end} дн. (до {fmt(task.end_date)})"
    )
    await call.answer()