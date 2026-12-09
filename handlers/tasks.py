from html import escape

from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import CallbackQuery, Message

import database
from keyboards import confirm_delete_kb, tasks_kb
from scheduler import schedule_task, unschedule_task
from utils import callback_id, day_label, fmt, is_active, parse_task_args

router = Router()

ADD_HELP = (
    "Формат:\n"
    "/add Название | дней | время | дата старта\n\n"
    "Примеры:\n"
    "/add Уроки английского | 30 | 12:00\n"
    "/add Бег | 21 | 07:30 | 15.12.2026\n\n"
    "Дата старта необязательна, по умолчанию это сегодня."
)


@router.message(Command("add"))
async def add_task(message: Message, command: CommandObject) -> None:
    try:
        title, days, remind_at, start = parse_task_args(command.args)
    except ValueError:
        await message.answer(ADD_HELP)
        return
    task = database.add_task(message.chat.id, title, days, remind_at, start)
    schedule_task(message.bot, task)
    await message.answer(
        f"✅ Задача создана: <b>{escape(title)}</b>\n"
        f"Дней: {days}, с {fmt(task.start_date)} по {fmt(task.end_date)}.\n"
        f"Напоминание каждый день в {remind_at:%H:%M}."
    )


@router.message(Command("tasks"))
async def list_tasks(message: Message) -> None:
    active = [t for t in database.get_tasks(message.chat.id) if is_active(t)]
    if not active:
        await message.answer("Активных задач нет. Создай первую: /add")
        return
    await message.answer(
        "\n".join(
            f"#{t.id} <b>{escape(t.title)}</b> — {day_label(t)}, напоминание в {t.remind_at:%H:%M}"
            for t in active
        )
    )


@router.message(Command("delete"))
async def choose_task(message: Message) -> None:
    tasks = database.get_tasks(message.chat.id)
    if not tasks:
        await message.answer("Задач пока нет.")
        return
    await message.answer("Какую задачу удалить?", reply_markup=tasks_kb(tasks, "del"))


@router.callback_query(F.data.startswith("del:"))
async def confirm_delete(call: CallbackQuery) -> None:
    task = database.get_task(callback_id(call.data), call.message.chat.id)
    if task is None:
        await call.answer("Задача не найдена", show_alert=True)
        return
    await call.message.edit_text(
        f"Удалить «{escape(task.title)}» вместе со всем прогрессом? Это нельзя отменить.",
        reply_markup=confirm_delete_kb(task.id),
    )
    await call.answer()


@router.callback_query(F.data.startswith("delyes:"))
async def delete_task(call: CallbackQuery) -> None:
    task = database.get_task(callback_id(call.data), call.message.chat.id)
    if task is None:
        await call.answer("Задача не найдена", show_alert=True)
        return
    database.delete_task(task.id)
    unschedule_task(task.id)
    await call.message.edit_text(f"🗑 Удалено: {escape(task.title)}")
    await call.answer()


@router.callback_query(F.data == "cancel")
async def cancel(call: CallbackQuery) -> None:
    await call.message.edit_text("Отменено.")
    await call.answer()