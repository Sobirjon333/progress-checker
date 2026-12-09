from datetime import date, datetime, time, timedelta
from html import escape

from config import MAX_DAYS, TIMEZONE
from models import Mark, Stats, Task

DATE_FORMAT = "%d.%m.%y"


def today() -> date:
    return datetime.now(TIMEZONE).date()


def fmt(d: date) -> str:
    return d.strftime(DATE_FORMAT)


def parse_date(text: str) -> date:
    for pattern in ("%Y-%m-%d", "%d.%m.%Y"):
        try:
            return datetime.strptime(text, pattern).date()
        except ValueError:
            pass
    raise ValueError(f"Не понимаю дату: {text}")


def parse_task_args(args: str | None) -> tuple[str, int, time, date]:
    parts = [p.strip() for p in (args or "").split("|")]
    if len(parts) not in (3, 4) or not parts[0] or len(parts[0]) > 60:
        raise ValueError("Неверный формат")
    days = int(parts[1])
    if not 1 <= days <= MAX_DAYS:
        raise ValueError("Неверное число дней")
    remind_at = datetime.strptime(parts[2], "%H:%M").time()
    start = parse_date(parts[3]) if len(parts) == 4 and parts[3] else today()
    return parts[0], days, remind_at, start


def callback_id(data: str) -> int:
    return int(data.split(":", 1)[1])


def day_number(task: Task) -> int:
    return (today() - task.start_date).days + 1


def is_active(task: Task) -> bool:
    return task.end_date >= today()


def day_label(task: Task) -> str:
    day = day_number(task)
    if day < 1:
        return f"старт {fmt(task.start_date)}"
    if day > task.days:
        return "завершена"
    return f"день {day} из {task.days}"


def calc_stats(task: Task, marks: list[Mark]) -> Stats:
    t = today()
    all_days = [task.start_date + timedelta(days=i) for i in range(task.days)]
    marked = {m.day for m in marks}
    done = [d for d in all_days if d in marked]
    missed = [d for d in all_days if d < t and d not in marked]
    return Stats(
        done_days=done,
        missed_days=missed,
        left=task.days - len(done) - len(missed),
        percent=round(len(done) / task.days * 100),
        days_to_end=max(0, (task.end_date - max(t, task.start_date)).days + 1),
    )


def short(title: str, limit: int = 16) -> str:
    return title if len(title) <= limit else title[: limit - 1] + "…"


def make_table(headers: list[str], rows: list[list]) -> str:
    widths = [max(len(str(cell)) for cell in column) for column in zip(headers, *rows)]

    def line(cells) -> str:
        return " | ".join(
            str(c).ljust(w) if i == 0 else str(c).rjust(w) for i, (c, w) in enumerate(zip(cells, widths))
        )

    separator = "-+-".join("-" * w for w in widths)
    return "\n".join([line(headers), separator, *(line(r) for r in rows)])


def calendar_text(task: Task, marks: list[Mark]) -> str:
    t, marked = today(), {m.day for m in marks}
    width = len(str(task.days))
    lines = []
    for i in range(task.days):
        d = task.start_date + timedelta(days=i)
        icon = "✅" if d in marked else "❌" if d < t else "⬜"
        note = "  ← сегодня" if d == t else ""
        lines.append(f"{icon} {i + 1:>{width}} · {fmt(d)}{note}")
    return "\n".join(lines)


def _dates(days: list[date]) -> str:
    return ", ".join(fmt(d) for d in days) or "—"


def progress_text(task: Task, stats: Stats) -> str:
    return (
        f"<b>{escape(task.title)}</b>\n"
        f"Сейчас: {day_label(task)}\n"
        f"Осталось дней: {stats.left}\n"
        f"Выполнено: {stats.percent}%\n"
        f"✅ Выполненные дни: {_dates(stats.done_days)}\n"
        f"❌ Пропущенные дни: {_dates(stats.missed_days)}"
    )