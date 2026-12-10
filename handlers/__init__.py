from aiogram import Router

from . import add, calendar, done, plan, progress, start, tasks


def get_router() -> Router:
    router = Router()
    # add последним: его обработчики ловят обычный текст (название, число дней и т.д.),
    # поэтому кнопки меню и команды должны быть разобраны раньше
    router.include_routers(start.router, tasks.router, done.router, progress.router, calendar.router, plan.router, add.router)
    return router
