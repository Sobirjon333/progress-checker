from html import escape

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message

import database
from keyboards import PROGRESS
from utils import calc_stats, make_table, progress_text, short

router = Router()

HEADERS = ["Задача", "Всего", "Выполн.", "Пропущ.", "Осталось", "%"]


@router.message(Command("progress"))
@router.message(F.text == PROGRESS)
@router.message(F.text.lower().contains("покажи прогресс"))
async def show_progress(message: Message) -> None:
    tasks = database.get_tasks(message.chat.id)
    if not tasks:
        await message.answer("Задач пока нет. Нажми «➕ Новая задача».")
        return
    rows, details = [], []
    for task in tasks:
        stats = calc_stats(task, database.get_marks(task.id))
        rows.append(
            [short(task.title), task.days, len(stats.done_days), len(stats.missed_days), stats.left, f"{stats.percent}%"]
        )
        details.append(progress_text(task, stats))
    await message.answer(f"<pre>{escape(make_table(HEADERS, rows))}</pre>")
    for text in details:
        await message.answer(text)