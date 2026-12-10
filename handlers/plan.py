from html import escape

from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

import database
from keyboards import SCHEDULE, main_menu_kb, plan_edit_kb
from study_plan import DEFAULT_PLANS, PARITY_NAMES, format_plan, parse_plan
from utils import callback_id, today

router = Router()


class EditPlan(StatesGroup):
    text = State()


@router.message(Command("schedule"))
@router.message(F.text == SCHEDULE)
async def show_plan(message: Message) -> None:
    plans = database.get_plans(message.chat.id)
    if not plans:  # первый раз: берём план из PDF, с этого момента идут уведомления
        for parity, plan in DEFAULT_PLANS.items():
            database.set_plan(message.chat.id, parity, plan)
        plans = DEFAULT_PLANS
        await message.answer("🔔 Уведомления по расписанию включены: напомню в начале каждого пункта.")
    current = today().day % 2
    for parity in (0, 1):
        mark = "  ← сегодня" if parity == current else ""
        await message.answer(f"<b>{PARITY_NAMES[parity]}</b>{mark}\n<pre>{escape(plans[parity])}</pre>")
    await message.answer("Что изменить?", reply_markup=plan_edit_kb())


@router.callback_query(F.data.startswith("plan:"))
async def start_edit(call: CallbackQuery, state: FSMContext) -> None:
    parity = callback_id(call.data)
    await state.set_state(EditPlan.text)
    await state.update_data(parity=parity)
    plan = database.get_plans(call.message.chat.id).get(parity, DEFAULT_PLANS[parity])
    await call.message.answer(
        f"Пришли новый план на <b>{PARITY_NAMES[parity].lower()}</b> целиком, по строке на пункт:\n"
        "<code>ЧЧ:ММ–ЧЧ:ММ Дело</code>\n\nТекущий (нажми, чтобы скопировать):\n"
        f"<code>{escape(plan)}</code>\n\n(Чтобы отменить, нажми любую кнопку меню.)"
    )
    await call.answer()


@router.message(EditPlan.text, F.text)
async def got_plan(message: Message, state: FSMContext) -> None:
    try:
        plan = format_plan(message.text)
    except ValueError as error:
        await message.answer(f"{escape(str(error))}\nИсправь и пришли план ещё раз.")
        return
    parity = (await state.get_data())["parity"]
    await state.clear()
    database.set_plan(message.chat.id, parity, plan)
    await message.answer(
        f"✅ {PARITY_NAMES[parity]} сохранены ({len(parse_plan(plan))} пунктов), уведомления обновлены.",
        reply_markup=main_menu_kb(),
    )
