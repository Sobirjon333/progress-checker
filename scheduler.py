import logging
from datetime import datetime, timedelta
from html import escape

from aiogram import Bot
from aiogram.exceptions import TelegramAPIError
from aiogram.types import InlineKeyboardMarkup
from apscheduler.jobstores.base import JobLookupError
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.date import DateTrigger

import database
from config import TIMEZONE
from keyboards import reminder_kb
from models import Task
from study_plan import parse_plan
from utils import calc_stats, day_number, fmt, is_active, today

scheduler = AsyncIOScheduler(timezone=TIMEZONE)


async def _send(bot: Bot, chat_id: int, text: str, markup: InlineKeyboardMarkup | None = None) -> None:
    try:
        await bot.send_message(chat_id, text, reply_markup=markup)
    except TelegramAPIError:  # например, пользователь заблокировал бота
        logging.exception("Не удалось отправить сообщение в чат %s", chat_id)


async def send_reminder(bot: Bot, task_id: int) -> None:
    task = database.get_task(task_id)
    if task is None:
        return
    day = day_number(task)
    if day < 1:
        return  # задача ещё не началась
    if day > task.days:
        unschedule_task(task_id)  # задача закончилась, напоминания больше не нужны
        return
    if today() in {m.day for m in database.get_marks(task_id)}:
        return  # сегодня уже выполнено
    await _send(
        bot,
        task.chat_id,
        f"Сегодня день {day} из {task.days}: {escape(task.title)}. Ты выполнил задачу?",
        reminder_kb(task.id),
    )


async def nightly_check(bot: Bot) -> None:
    """Каждую ночь: сообщает о вчерашнем пропуске и подводит итог, если задача закончилась вчера."""
    yesterday = today() - timedelta(days=1)
    for task in database.get_tasks():
        if not task.start_date <= yesterday <= task.end_date:
            continue
        marks = database.get_marks(task.id)
        if yesterday not in {m.day for m in marks}:
            number = (yesterday - task.start_date).days + 1
            await _send(
                bot,
                task.chat_id,
                f"❌ Вчера ({fmt(yesterday)}) пропущено: {escape(task.title)} (день {number} из {task.days}).",
            )
        if yesterday == task.end_date:
            stats = calc_stats(task, marks)
            await _send(
                bot,
                task.chat_id,
                f"🏁 Задача «{escape(task.title)}» завершена!\n"
                f"Выполнено {len(stats.done_days)} из {task.days} ({stats.percent}%), "
                f"пропущено {len(stats.missed_days)}.",
            )


async def plan_tick(bot: Bot) -> None:
    """Каждую минуту: уведомляет о пунктах расписания, которые начинаются сейчас."""
    now = datetime.now(TIMEZONE)
    hm = now.strftime("%H:%M")
    for chat_id, plan in database.get_plans_for(now.day % 2):
        for start, end, title in parse_plan(plan):
            if start == hm:
                await _send(bot, chat_id, f"🔔 {start}–{end}: {escape(title)}")


def schedule_task(bot: Bot, task: Task) -> None:
    scheduler.add_job(
        send_reminder,
        CronTrigger(hour=task.remind_at.hour, minute=task.remind_at.minute, timezone=TIMEZONE),
        args=[bot, task.id],
        id=f"remind_{task.id}",
        replace_existing=True,
    )


def unschedule_task(task_id: int) -> None:
    for job_id in (f"remind_{task_id}", f"later_{task_id}"):
        try:
            scheduler.remove_job(job_id)
        except JobLookupError:
            pass


def snooze(bot: Bot, task_id: int, minutes: int = 60) -> bool:
    """Повторное напоминание через час. False, если оно выпало бы уже на следующий день."""
    run_at = datetime.now(TIMEZONE) + timedelta(minutes=minutes)
    if run_at.date() != today():
        return False
    scheduler.add_job(
        send_reminder,
        DateTrigger(run_date=run_at),
        args=[bot, task_id],
        id=f"later_{task_id}",
        replace_existing=True,
    )
    return True


def start_scheduler(bot: Bot) -> None:
    for task in database.get_tasks():
        if is_active(task):
            schedule_task(bot, task)
    scheduler.add_job(
        nightly_check,
        CronTrigger(hour=0, minute=1, timezone=TIMEZONE),
        args=[bot],
        id="nightly_check",
        replace_existing=True,
    )
    scheduler.add_job(plan_tick, CronTrigger(minute="*", timezone=TIMEZONE), args=[bot], id="plan_tick", replace_existing=True)
    scheduler.start()
