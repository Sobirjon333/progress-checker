from datetime import date, datetime, timedelta
from html import escape

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

import database
from config import MAX_DAYS
from keyboards import NEW, days_kb, main_menu_kb, start_kb, time_kb
from scheduler import schedule_task
from utils import fmt, parse_date, today

router = Router()


class NewTask(StatesGroup):
    title = State()
    days = State()
    custom_days = State()  # число дней, введённое вручную
    remind = State()
    custom_time = State()  # время, введённое вручную
    start = State()
    custom_date = State()  # дата старта, введённая вручную


async def ask_days(message: Message, state: FSMContext) -> None:
    await state.set_state(NewTask.days)
    await message.answer("На сколько дней задача?", reply_markup=days_kb())


async def ask_time(message: Message, state: FSMContext) -> None:
    await state.set_state(NewTask.remind)
    await message.answer("Во сколько напоминать каждый день?", reply_markup=time_kb())


async def ask_start(message: Message, state: FSMContext) -> None:
    await state.set_state(NewTask.start)
    await message.answer("Когда начать?", reply_markup=start_kb())


async def finish(message: Message, state: FSMContext, start: date) -> None:
    data = await state.get_data()
    await state.clear()
    remind_at = datetime.strptime(data["remind_at"], "%H:%M").time()
    task = database.add_task(message.chat.id, data["title"], data["days"], remind_at, start)
    schedule_task(message.bot, task)
    await message.answer(
        f"✅ Задача создана: <b>{escape(task.title)}</b>\n"
        f"Дней: {task.days}, с {fmt(task.start_date)} по {fmt(task.end_date)}.\n"
        f"Напоминание каждый день в {data['remind_at']}.",
        reply_markup=main_menu_kb(),
    )


@router.message(Command("add"))
@router.message(F.text == NEW)
async def start_add(message: Message, state: FSMContext) -> None:
    await state.set_state(NewTask.title)
    await message.answer(
        "Как назвать задачу? Напиши название, например: Уроки английского\n"
        "(Чтобы отменить, нажми любую кнопку меню.)",
        reply_markup=main_menu_kb(),
    )


@router.message(NewTask.title, F.text)
async def got_title(message: Message, state: FSMContext) -> None:
    title = message.text.strip()
    if len(title) > 60:
        await message.answer("Слишком длинное название, до 60 символов. Напиши короче.")
        return
    await state.update_data(title=title)
    await ask_days(message, state)


@router.callback_query(NewTask.days, F.data.startswith("days:"))
async def pick_days(call: CallbackQuery, state: FSMContext) -> None:
    value = call.data.split(":", 1)[1]
    if value == "other":
        await state.set_state(NewTask.custom_days)
        await call.message.edit_text(f"Напиши число дней, от 1 до {MAX_DAYS}:")
    else:
        await state.update_data(days=int(value))
        await call.message.edit_text(f"Дней: {value}")
        await ask_time(call.message, state)
    await call.answer()


@router.message(NewTask.custom_days, F.text)
async def got_custom_days(message: Message, state: FSMContext) -> None:
    text = message.text.strip()
    if not (text.isdigit() and 1 <= int(text) <= MAX_DAYS):
        await message.answer(f"Нужно число от 1 до {MAX_DAYS}. Попробуй ещё раз:")
        return
    await state.update_data(days=int(text))
    await ask_time(message, state)


@router.callback_query(NewTask.remind, F.data.startswith("time:"))
async def pick_time(call: CallbackQuery, state: FSMContext) -> None:
    value = call.data.split(":", 1)[1]
    if value == "other":
        await state.set_state(NewTask.custom_time)
        await call.message.edit_text("Напиши время в формате ЧЧ:ММ, например 18:30:")
    else:
        await state.update_data(remind_at=value)
        await call.message.edit_text(f"Напоминание в {value}")
        await ask_start(call.message, state)
    await call.answer()


@router.message(NewTask.custom_time, F.text)
async def got_custom_time(message: Message, state: FSMContext) -> None:
    try:
        value = datetime.strptime(message.text.strip().replace(".", ":"), "%H:%M").strftime("%H:%M")
    except ValueError:
        await message.answer("Не понял время. Напиши так: 18:30")
        return
    await state.update_data(remind_at=value)
    await ask_start(message, state)


@router.callback_query(NewTask.start, F.data.startswith("start:"))
async def pick_start(call: CallbackQuery, state: FSMContext) -> None:
    value = call.data.split(":", 1)[1]
    if value == "other":
        await state.set_state(NewTask.custom_date)
        await call.message.edit_text("Напиши дату старта, например 15.12.2026:")
    else:
        start = today() + timedelta(days=1 if value == "tomorrow" else 0)
        await call.message.edit_text(f"Старт: {fmt(start)}")
        await finish(call.message, state, start)
    await call.answer()


@router.message(NewTask.custom_date, F.text)
async def got_custom_date(message: Message, state: FSMContext) -> None:
    try:
        start = parse_date(message.text.strip())
    except ValueError:
        await message.answer("Не понял дату. Напиши так: 15.12.2026")
        return
    await finish(message, state, start)
