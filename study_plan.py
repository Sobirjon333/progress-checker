import re
from datetime import datetime

# Расписание из weekly_study_schedule.pdf. Ключ — остаток от деления числа месяца на 2: 0 чётные, 1 нечётные.
DEFAULT_PLANS = {
    0: """00:00–06:30 Сон
06:30–07:30 Подъём, завтрак, сборы
08:00–11:00 Дополнительные уроки
11:00–11:30 Дорога / отдых
11:30–12:30 IELTS — Reading
12:30–13:00 Обед
13:00–13:30 Дорога / подготовка
13:30–15:00 IT
15:00–15:20 Перерыв / перекус
15:20–16:20 SAT — Math
16:20–17:00 Работа в SDS
17:00–18:30 Математика
18:30–19:00 Дорога домой
19:00–19:40 Ужин
19:40–20:40 Домашнее задание по английскому и арабскому
20:40–21:20 Работа в SDS / проверка задач
21:20–22:00 IELTS — Listening
22:00–22:30 Отдых
22:30–00:00 Свободное время, спокойная подготовка ко сну""",
    1: """00:00–06:30 Сон
06:30–07:30 Подъём, завтрак, сборы
08:00–11:00 Дополнительные уроки
11:00–11:30 Отдых
11:30–12:30 SAT — English / Reading & Writing
12:30–13:00 Обед
13:00–14:00 IELTS — Writing
14:00–15:00 Работа в SDS
15:00–15:30 Перерыв / дорога
15:30–16:50 Английский
16:50–17:30 Отдых и перекус
17:30–18:30 Домашнее задание по английскому
18:30–19:00 Подготовка к арабскому / дорога
19:00–20:30 Арабский
20:30–21:00 Дорога домой
21:00–21:30 Ужин
21:30–22:00 Домашнее задание по арабскому
22:00–22:40 Работа в SDS / проверка задач
22:40–23:00 Отдых
23:00–00:00 Свободное время, спокойная подготовка ко сну""",
}
PARITY_NAMES = {0: "Чётные дни", 1: "Нечётные дни"}

LINE = re.compile(r"^(\d{1,2}[:.]\d{2})\s*[–—-]\s*(\d{1,2}[:.]\d{2})\s+(.+)$")


def _hm(text: str) -> str:
    return datetime.strptime(text.replace(".", ":"), "%H:%M").strftime("%H:%M")


def parse_plan(text: str) -> list[tuple[str, str, str]]:
    """Строки «ЧЧ:ММ–ЧЧ:ММ Дело» → [(начало, конец, дело)]. ValueError с номером плохой строки."""
    items = []
    for number, line in enumerate(text.strip().splitlines(), 1):
        if not line.strip():
            continue
        match = LINE.match(line.strip())
        try:
            items.append((_hm(match[1]), _hm(match[2]), match[3].strip()))
        except (TypeError, ValueError):
            raise ValueError(f"Строка {number} непонятна: {line.strip()}")
    if not items:
        raise ValueError("План пустой")
    return items


def format_plan(text: str) -> str:
    return "\n".join(f"{start}–{end} {title}" for start, end, title in parse_plan(text))


if __name__ == "__main__":
    assert parse_plan("8.00 - 9:30 Математика") == [("08:00", "09:30", "Математика")]
    assert len(parse_plan(DEFAULT_PLANS[0])) == 19 and len(parse_plan(DEFAULT_PLANS[1])) == 20
    try:
        parse_plan("утром математика")
        raise AssertionError
    except ValueError:
        pass
    print("ok")
