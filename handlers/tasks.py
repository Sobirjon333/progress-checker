from html import escape

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import CallbackQuery, Message

import database
from keyboards import DELETE, TASKS, confirm_delete_kb, tasks_kb
from scheduler import unschedule_task
from utils import callback_id, day_label, is_active

router = Router()


@router.message(Command("tasks"))
@router.message(F.text == TASKS)
async def list_tasks(message: Message) -> None:
    active = [t for t in database.get_tasks(message.chat.id) if is_active(t)]
    if not active:
        await message.answer("Активных задач нет. Нажми «➕ Новая задача».")
        return
    await message.answer(
        "\n".join(
            f"#{t.id} <b>{escape(t.title)}</b> — {day_label(t)}, напоминание в {t.remind_at:%H:%M}"
            for t in active
        )
    )


@router.message(Command("delete"))
@router.message(F.text == DELETE)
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