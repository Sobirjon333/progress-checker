from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from models import Task


def reminder_kb(task_id: int) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Выполнил", callback_data=f"ok:{task_id}")
    kb.button(text="⏳ Позже", callback_data=f"later:{task_id}")
    return kb.as_markup()


def tasks_kb(tasks: list[Task], prefix: str) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for task in tasks:
        kb.button(text=f"#{task.id} {task.title}", callback_data=f"{prefix}:{task.id}")
    kb.adjust(1)
    return kb.as_markup()


def confirm_delete_kb(task_id: int) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="🗑 Да, удалить", callback_data=f"delyes:{task_id}")
    kb.button(text="Отмена", callback_data="cancel")
    return kb.as_markup()