from aiogram import Router

from . import calendar, done, progress, start, tasks


def get_router() -> Router:
    router = Router()
    router.include_routers(start.router, tasks.router, done.router, progress.router, calendar.router)
    return router