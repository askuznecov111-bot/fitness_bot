from aiogram import types, F
from datetime import datetime, timedelta
import os
import json


def load_progress(user_id):
    path = os.path.join('user_data', f"progress_{user_id}.json")
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}
    except:
        return {}


def load_habit(user_id):
    path = os.path.join('user_data', f"habit_{user_id}.json")
    try:
        if os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        return {}
    except:
        return {}


def week_dates():
    today = datetime.now()
    week = [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]
    return week


async def report_handler(message: types.Message):
    from main import log_activity
    log_activity(message.from_user.id, "report")
    user_id = message.from_user.id
    week = week_dates()
    progress = load_progress(user_id)
    habits = load_habit(user_id)

    txt = "📊 Твой прогресс за неделю:\n\n"
    for day in week:
        txt += f"📅 {day}: "
        txt += f"{progress.get(day, '—')}"
        if day in habits and habits[day]:
            txt += " | ✅ " + ", ".join([h.replace('✅ ', '') for h in habits[day]])
        txt += "\n"

    await message.answer(txt)


def register_report_handlers(dp):
    dp.message.register(report_handler, F.text == "📈 Мой прогресс")
