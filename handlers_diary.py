from aiogram import types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
import os, json

class HabitStates(StatesGroup):
    marking = State()

kb_habit = types.ReplyKeyboardMarkup(
    keyboard=[
        [types.KeyboardButton(text="✅ Пью воду"),
         types.KeyboardButton(text="✅ Сплю 8 часов"),
         types.KeyboardButton(text="✅ Гуляю каждый день"),
         types.KeyboardButton(text="📅 Завершить")]
    ],
    resize_keyboard=True,
    input_field_placeholder="Отметь привычки"
)

def save_progress(user_id, date_str, trained):
    path = os.path.join('user_data', f"progress_{user_id}.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            progress = json.load(f)
    else:
        progress = {}
    progress[date_str] = trained
    with open(path, "w", encoding="utf-8") as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)

def save_habit(user_id, date_str, habits):
    path = os.path.join('user_data', f"habit_{user_id}.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            hd = json.load(f)
    else:
        hd = {}
    hd[date_str] = habits
    with open(path, "w", encoding="utf-8") as f:
        json.dump(hd, f, ensure_ascii=False, indent=2)

async def mark_day(message: types.Message, state: FSMContext):
    from main import log_activity
    log_activity(message.from_user.id, "mark_day")
    today = datetime.now().strftime("%Y-%m-%d")
    await message.answer(
        f"Сегодня: {today}\nТренировался сегодня?",
        reply_markup=types.ReplyKeyboardMarkup(
            keyboard=[
                [types.KeyboardButton(text="✅ Был тренинг"), types.KeyboardButton(text="❌ Нет тренировки")]
            ], resize_keyboard=True
        )
    )

async def mark_training(message: types.Message, state: FSMContext):
    today = datetime.now().strftime("%Y-%m-%d")
    trained = message.text == "✅ Был тренинг"
    save_progress(message.from_user.id, today, "Тренировка" if trained else "Отдых")
    await message.answer("Теперь отметь привычки (что ты соблюдал сегодня):", reply_markup=kb_habit)
    await state.set_state(HabitStates.marking)
    await state.update_data(habits=[])

async def habit_mark_handler(message: types.Message, state: FSMContext):
    data = await state.get_data()
    habits = data.get("habits", [])
    if message.text not in habits:
        habits.append(message.text)
        await state.update_data(habits=habits)
    await message.answer("Отмечено! Если что-то ещё — жми кнопку. Если всё — жми 📅 Завершить.")

async def habit_finish(message: types.Message, state: FSMContext):
    today = datetime.now().strftime("%Y-%m-%d")
    data = await state.get_data()
    habits = data.get("habits", [])
    save_habit(message.from_user.id, today, habits)
    from main import log_activity
    log_activity(message.from_user.id, f"habits_saved: {len(habits)}")
    txt = "Готово! Зафиксировано:\n"
    txt += "\n".join(habits) if habits else "Без привычек"
    await message.answer(txt)
    await state.clear()

def register_diary_handlers(dp):
    dp.message.register(mark_day, F.text == "📅 Отметить день")
    dp.message.register(mark_training, F.text.in_(["✅ Был тренинг", "❌ Нет тренировки"]))
    dp.message.register(habit_mark_handler, HabitStates.marking, F.text.in_(["✅ Пью воду", "✅ Сплю 8 часов", "✅ Гуляю каждый день"]))
    dp.message.register(habit_finish, HabitStates.marking, F.text == "📅 Завершить")
