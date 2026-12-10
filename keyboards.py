from aiogram.types import InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from models import Task

NEW = "➕ Новая задача"
TASKS = "📋 Мои задачи"
DONE = "✅ Отметить сегодня"
PROGRESS = "📊 Прогресс"
CALENDAR = "📅 Календарь"
DELETE = "🗑 Удалить"
SCHEDULE = "🗓 Моё расписание"
MENU_BUTTONS = {NEW, TASKS, DONE, PROGRESS, CALENDAR, DELETE, SCHEDULE}


def main_menu_kb() -> ReplyKeyboardMarkup:
    rows = [[NEW, TASKS], [DONE, PROGRESS], [CALENDAR, DELETE], [SCHEDULE]]
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=text) for text in row] for row in rows],
        resize_keyboard=True,
        is_persistent=True,
    )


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


def days_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for days in (7, 14, 21, 30, 60, 90):
        kb.button(text=str(days), callback_data=f"days:{days}")
    kb.button(text="✏️ Другое", callback_data="days:other")
    kb.adjust(3)
    return kb.as_markup()


def time_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for at in ("07:00", "09:00", "12:00", "15:00", "18:00", "21:00"):
        kb.button(text=at, callback_data=f"time:{at}")
    kb.button(text="✏️ Другое", callback_data="time:other")
    kb.adjust(3)
    return kb.as_markup()


def start_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="Сегодня", callback_data="start:today")
    kb.button(text="Завтра", callback_data="start:tomorrow")
    kb.button(text="✏️ Другая дата", callback_data="start:other")
    kb.adjust(2, 1)
    return kb.as_markup()


def plan_edit_kb() -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    kb.button(text="✏️ Изменить чётные", callback_data="plan:0")
    kb.button(text="✏️ Изменить нечётные", callback_data="plan:1")
    kb.adjust(1)
    return kb.as_markup()
