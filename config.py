import os
from zoneinfo import ZoneInfo

from dotenv import load_dotenv

load_dotenv()  

BOT_TOKEN = os.getenv("BOT_TOKEN")
if not BOT_TOKEN:
    raise SystemExit("Не найден BOT_TOKEN. Создай файл .env по образцу .env.example")

TIMEZONE = ZoneInfo(os.getenv("TIMEZONE", "Asia/Samarkand"))
DB_PATH = os.getenv("DB_PATH", "bot.db")
MAX_DAYS = 120  
TIMEZONE=ZoneInfo("Asia/Samarkand") 