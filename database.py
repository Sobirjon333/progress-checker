import sqlite3
from contextlib import contextmanager
from datetime import date, time

from config import DB_PATH
from models import Mark, Task


@contextmanager
def _connect():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        with conn:  
            yield conn
    finally:
        conn.close()


def init_db() -> None:
    with _connect() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                days INTEGER NOT NULL,
                remind_at TEXT NOT NULL,
                start_date TEXT NOT NULL
            );
            CREATE TABLE IF NOT EXISTS marks (
                task_id INTEGER NOT NULL,
                day TEXT NOT NULL,
                PRIMARY KEY (task_id, day)
            );
            CREATE TABLE IF NOT EXISTS plans (
                chat_id INTEGER NOT NULL,
                parity INTEGER NOT NULL,
                plan TEXT NOT NULL,
                PRIMARY KEY (chat_id, parity)
            );
            """
        )


def _to_task(row: sqlite3.Row) -> Task:
    return Task(
        id=row["id"],
        chat_id=row["chat_id"],
        title=row["title"],
        days=row["days"],
        remind_at=time.fromisoformat(row["remind_at"]),
        start_date=date.fromisoformat(row["start_date"]),
    )


def add_task(chat_id: int, title: str, days: int, remind_at: time, start_date: date) -> Task:
    with _connect() as conn:
        cur = conn.execute(
            "INSERT INTO tasks (chat_id, title, days, remind_at, start_date) VALUES (?, ?, ?, ?, ?)",
            (chat_id, title, days, remind_at.strftime("%H:%M"), start_date.isoformat()),
        )
    return Task(cur.lastrowid, chat_id, title, days, remind_at, start_date)


def get_task(task_id: int, chat_id: int | None = None) -> Task | None:
    """Если передан chat_id, задача вернётся только когда она принадлежит этому чату."""
    sql, params = "SELECT * FROM tasks WHERE id = ?", [task_id]
    if chat_id is not None:
        sql, params = sql + " AND chat_id = ?", [task_id, chat_id]
    with _connect() as conn:
        row = conn.execute(sql, params).fetchone()
    return _to_task(row) if row else None


def get_tasks(chat_id: int | None = None) -> list[Task]:
    """Задачи одного чата или вообще все, если chat_id не указан."""
    sql, params = "SELECT * FROM tasks", ()
    if chat_id is not None:
        sql, params = sql + " WHERE chat_id = ?", (chat_id,)
    with _connect() as conn:
        rows = conn.execute(sql + " ORDER BY id", params).fetchall()
    return [_to_task(row) for row in rows]


def delete_task(task_id: int) -> None:
    with _connect() as conn:
        conn.execute("DELETE FROM marks WHERE task_id = ?", (task_id,))
        conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))


def add_mark(task_id: int, day: date) -> None:
    with _connect() as conn:
        conn.execute("INSERT OR IGNORE INTO marks (task_id, day) VALUES (?, ?)", (task_id, day.isoformat()))


def get_marks(task_id: int) -> list[Mark]:
    with _connect() as conn:
        rows = conn.execute("SELECT day FROM marks WHERE task_id = ? ORDER BY day", (task_id,)).fetchall()
    return [Mark(task_id, date.fromisoformat(row["day"])) for row in rows]


def get_plans(chat_id: int) -> dict[int, str]:
    """Расписание чата: {0: чётные дни, 1: нечётные дни}."""
    with _connect() as conn:
        rows = conn.execute("SELECT parity, plan FROM plans WHERE chat_id = ?", (chat_id,)).fetchall()
    return {row["parity"]: row["plan"] for row in rows}


def get_plans_for(parity: int) -> list[tuple[int, str]]:
    with _connect() as conn:
        rows = conn.execute("SELECT chat_id, plan FROM plans WHERE parity = ?", (parity,)).fetchall()
    return [(row["chat_id"], row["plan"]) for row in rows]


def set_plan(chat_id: int, parity: int, plan: str) -> None:
    with _connect() as conn:
        conn.execute("INSERT OR REPLACE INTO plans (chat_id, parity, plan) VALUES (?, ?, ?)", (chat_id, parity, plan))
