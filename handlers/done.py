from html import escape

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

import database
from keyboards import DONE, tasks_kb
from scheduler import snooze
from utils import calc_stats, callback_id, day_number, is_active, today

router = Router()


@router.message(Command("done"))
@router.message(F.text == DONE)
async def choose_task(message: Message) -> None:
    active = [t for t in database.get_tasks(message.chat.id) if is_active(t)]
    if not active:
        await message.answer("Активных задач нет. Нажми «➕ Новая задача».")
        return
    await message.answer("Какую задачу отметить выполненной за сегодня?", reply_markup=tasks_kb(active, "ok"))


@router.callback_query(F.data.startswith("ok:"))
async def mark_done(call: CallbackQuery) -> None:
    task = database.get_task(callback_id(call.data), call.message.chat.id)
    if task is None:
        await call.answer("Задача не найдена", show_alert=True)
        return
    day = day_number(task)
    if not 1 <= day <= task.days:
        await call.answer("Сегодня эта задача не идёт: она ещё не началась или уже закончилась.", show_alert=True)
        return
    database.add_mark(task.id, today())  # отметка всегда за сегодняшний день
    stats = calc_stats(task, database.get_marks(task.id))
    await call.message.edit_text(
        f"✅ Записано: <b>{escape(task.title)}</b>, день {day} из {task.days}.\n"
        f"Выполнено {len(stats.done_days)} из {task.days} ({stats.percent}%). Так держать!"
    )
    await call.answer()


@router.callback_query(F.data.startswith("later:"))
async def remind_later(call: CallbackQuery) -> None:
    task = database.get_task(callback_id(call.data), call.message.chat.id)
    if task is None:
        await call.answer("Задача не найдена", show_alert=True)
        return
    if not snooze(call.bot, task.id):
        await call.answer("До конца дня меньше часа. Отметь задачу позже кнопкой «✅ Отметить сегодня»", show_alert=True)
        return
    await call.message.edit_text(f"⏳ Напомню через час: {escape(task.title)}")
    await call.answer()