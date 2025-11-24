from config import MOTIVATION_LIST, GOALS, DIAGNOSES, EXPERIENCES
import os, logging, json, random
from dotenv import load_dotenv
from datetime import datetime, timedelta
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove

REQUIRED_DIRS = ['food_photos', 'user_data', 'webapp']
for directory in REQUIRED_DIRS:
    if not os.path.exists(directory):
        os.makedirs(directory)

def log_activity(user_id, action):
    path = os.path.join('user_data', 'activity.log')
    log_str = f"{datetime.now().isoformat()} | {user_id} | {action}\n"
    with open(path, "a", encoding="utf-8") as f:
        f.write(log_str)

load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher()

def save_user_profile(user_id, data):
    path = os.path.join('user_data', 'user_data.json')
    all_data = json.load(open(path, "r", encoding="utf-8")) if os.path.exists(path) else {}
    all_data[str(user_id)] = data
    with open(path, "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)

def load_user_profile(user_id):
    path = os.path.join('user_data', 'user_data.json')
    if os.path.exists(path):
        all_data = json.load(open(path, "r", encoding="utf-8"))
        return all_data.get(str(user_id), None)
    return None

def save_progress(user_id, date_str, trained):
    path = os.path.join('user_data', f"progress_{user_id}.json")
    progress = json.load(open(path, "r", encoding="utf-8")) if os.path.exists(path) else {}
    progress[date_str] = trained
    with open(path, "w", encoding="utf-8") as f:
        json.dump(progress, f, ensure_ascii=False, indent=2)

def save_habit(user_id, date_str, habits):
    path = os.path.join('user_data', f"habit_{user_id}.json")
    hd = json.load(open(path, "r", encoding="utf-8")) if os.path.exists(path) else {}
    hd[date_str] = habits
    with open(path, "w", encoding="utf-8") as f:
        json.dump(hd, f, ensure_ascii=False, indent=2)

def load_progress(user_id):
    path = os.path.join('user_data', f"progress_{user_id}.json")
    return json.load(open(path, "r", encoding="utf-8")) if os.path.exists(path) else {}

def load_habit(user_id):
    path = os.path.join('user_data', f"habit_{user_id}.json")
    return json.load(open(path, "r", encoding="utf-8")) if os.path.exists(path) else {}

def save_schedule(user_id, weekday, time_str):
    path = os.path.join('user_data', f"schedule_{user_id}.json")
    data = json.load(open(path, "r", encoding="utf-8")) if os.path.exists(path) else {}
    data[weekday] = time_str
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def random_motivation():
    return random.choice(MOTIVATION_LIST)

def week_dates():
    today = datetime.now()
    return [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]

class Profile(StatesGroup):
    level = State()
    gender = State()
    weight = State()
    height = State()
    age = State()
    goal = State()
    diagnosis = State()
    experience = State()

class HabitStates(StatesGroup):
    marking = State()

class ScheduleStates(StatesGroup):
    wait_day = State()
    wait_time = State()

main_keyboard = types.ReplyKeyboardMarkup(
    keyboard=[
        [types.KeyboardButton(text="👶 Я новичок"), types.KeyboardButton(text="💪 Я опытный")],
        [types.KeyboardButton(text="📝 Получить программу"), types.KeyboardButton(text="ℹ️ Помощь")],
        [types.KeyboardButton(text="📅 Отметить день"), types.KeyboardButton(text="📈 Мой прогресс")],
        [types.KeyboardButton(text="🗓️ Расписание")]
    ],
    resize_keyboard=True
)

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    user_profile = load_user_profile(message.from_user.id)
    motivation = random_motivation()
    txt = motivation + "\n\n"
    log_activity(message.from_user.id, "start")
    if user_profile:
        txt += f"Профиль:\nПол: {user_profile.get('gender')}\nВес: {user_profile.get('weight')}кг\nВозраст: {user_profile.get('age')}\nЦель: {user_profile.get('goal')}"
    else:
        txt += "Я твой ИИ-тренер. С чего начнем?"
    await message.answer(txt, reply_markup=main_keyboard)

@dp.message(F.text.in_({"👶 Я новичок", "💪 Я опытный"}))
async def start_survey(message: types.Message, state: FSMContext):
    await state.update_data(level=message.text)
    kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Мужской"), KeyboardButton(text="Женский")]], resize_keyboard=True)
    await message.answer("Укажи пол:", reply_markup=kb)
    await state.set_state(Profile.gender)

@dp.message(Profile.gender, F.text.in_({"Мужской", "Женский"}))
async def survey_gender(message: types.Message, state: FSMContext):
    await state.update_data(gender=message.text)
    await message.answer("Введи вес (кг):", reply_markup=ReplyKeyboardRemove())
    await state.set_state(Profile.weight)

@dp.message(Profile.weight)
async def process_weight(message: types.Message, state: FSMContext):
    if not message.text.isdigit() or not (30 <= int(message.text) <= 300):
        await message.answer("Введи число от 30 до 300")
        return
    await state.update_data(weight=int(message.text))
    await state.set_state(Profile.height)
    await message.answer("Введи рост (см):")

@dp.message(Profile.height)
async def process_height(message: types.Message, state: FSMContext):
    if not message.text.isdigit() or not (100 <= int(message.text) <= 250):
        await message.answer("Введи число от 100 до 250")
        return
    await state.update_data(height=int(message.text))
    await state.set_state(Profile.age)
    await message.answer("Введи возраст:")

@dp.message(Profile.age)
async def process_age(message: types.Message, state: FSMContext):
    if not message.text.isdigit() or not (10 <= int(message.text) <= 100):
        await message.answer("Введи число от 10 до 100")
        return
    await state.update_data(age=int(message.text))
    await state.set_state(Profile.goal)
    kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=g)] for g in GOALS], resize_keyboard=True)
    await message.answer("Выбери цель:", reply_markup=kb)

@dp.message(Profile.goal, F.text.in_(GOALS))
async def process_goal(message: types.Message, state: FSMContext):
    await state.update_data(goal=message.text)
    kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=d)] for d in DIAGNOSES], resize_keyboard=True)
    await message.answer("Выбери ограничения:", reply_markup=kb)
    await state.set_state(Profile.diagnosis)

@dp.message(Profile.diagnosis, F.text.in_(DIAGNOSES))
async def process_diag(message: types.Message, state: FSMContext):
    await state.update_data(diagnosis=message.text)
    kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text=e)] for e in EXPERIENCES], resize_keyboard=True)
    await message.answer("Выбери опыт:", reply_markup=kb)
    await state.set_state(Profile.experience)

@dp.message(Profile.experience, F.text.in_(EXPERIENCES))
async def process_experience(message: types.Message, state: FSMContext):
    cur_data = await state.get_data()
    old_ex = cur_data.get("experience", "")
    experience = old_ex + ", " + message.text if old_ex else message.text
    await state.update_data(experience=experience)
    if "ничего" in message.text.lower() or len(experience.split(",")) >= 5:
        data = await state.get_data()
        save_user_profile(message.from_user.id, data)
        log_activity(message.from_user.id, "survey_completed")
        await message.answer("✅ Анкета завершена!", reply_markup=main_keyboard)
        await state.clear()
    else:
        await message.answer("Ещё упражнение?")


@dp.message(F.text == "📅 Отметить день")
async def mark_day(message: types.Message):
    log_activity(message.from_user.id, "mark_day")
    today = datetime.now().strftime("%Y-%m-%d")
    kb = ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="✅ Был тренинг"), KeyboardButton(text="❌ Нет")]],
                             resize_keyboard=True)
    await message.answer(f"Дата: {today}\nТренировался?", reply_markup=kb)


@dp.message(F.text.in_(["✅ Был тренинг", "❌ Нет"]))
async def mark_training(message: types.Message, state: FSMContext):
    today = datetime.now().strftime("%Y-%m-%d")
    trained = "Тренировка" if message.text == "✅ Был тренинг" else "Отдых"
    save_progress(message.from_user.id, today, trained)
    kb = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="✅ Пью воду"), KeyboardButton(text="✅ Сплю 8ч"), KeyboardButton(text="✅ Гуляю"),
         KeyboardButton(text="📅 Готово")]], resize_keyboard=True)
    await message.answer("Привычки?", reply_markup=kb)
    await state.set_state(HabitStates.marking)
    await state.update_data(habits=[])


@dp.message(HabitStates.marking, F.text.in_(["✅ Пью воду", "✅ Сплю 8ч", "✅ Гуляю"]))
async def habit_mark(message: types.Message, state: FSMContext):
    data = await state.get_data()
    habits = data.get("habits", [])
    if message.text not in habits:
        habits.append(message.text)
        await state.update_data(habits=habits)
    await message.answer("Отмечено! Ещё?")


@dp.message(HabitStates.marking, F.text == "📅 Готово")
async def habit_done(message: types.Message, state: FSMContext):
    today = datetime.now().strftime("%Y-%m-%d")
    data = await state.get_data()
    habits = data.get("habits", [])
    save_habit(message.from_user.id, today, habits)
    log_activity(message.from_user.id, "habits_saved")
    await message.answer("✅ Сохранено!", reply_markup=main_keyboard)
    await state.clear()


@dp.message(F.text == "ℹ️ Помощь")
async def help_handler(message: types.Message):
    log_activity(message.from_user.id, "help")
    await message.answer(
        "📋 Возможности:\n1️⃣ Пройди анкету\n2️⃣ Отмечай тренировки\n3️⃣ Веди дневник привычек\n4️⃣ Получай программу\n5️⃣ Смотри прогресс")


@dp.message(F.text == "📝 Получить программу")
async def get_program(message: types.Message):
    user_profile = load_user_profile(message.from_user.id)
    log_activity(message.from_user.id, "get_program")
    if not user_profile:
        await message.answer("Сначала пройди анкету!")
        return

    level = user_profile['level']
    gender = user_profile['gender']
    weight = user_profile['weight']
    height = user_profile['height']
    age = user_profile['age']
    goal = user_profile['goal']
    diagnosis = user_profile['diagnosis']
    experience = user_profile['experience']

    if gender.startswith("М"):
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    caloric = bmr * (1.6 if "опытный" in level.lower() else 1.4)
    if goal == "Похудение":
        caloric *= 0.8
    elif goal == "Набор массы":
        caloric *= 1.15

    restrictions = []
    if "спине" in diagnosis.lower():
        restrictions.append("❌ Без осевых нагрузок")
    if "сустав" in diagnosis.lower() or "колени" in diagnosis.lower():
        restrictions.append("❌ Без глубоких приседаний")
    if "гипертония" in diagnosis.lower():
        restrictions.append("❌ Без задержек дыхания")
    if not restrictions:
        restrictions.append("✅ Ограничений нет")

    food_tips = ""
    if goal == "Похудение":
        food_tips = "🍎 Часто, маленькие порции, клетчатка, без быстрых углеводов"
    elif goal == "Набор массы":
        food_tips = "🥩 Белок + углеводы, еда после тренировки, орехи, масла"
    else:
        food_tips = "🥗 Соблюдай режим, БЖУ, овощи и фрукты"

    ex_tips = "🎯 Учись технике с нуля" if "ничего" in experience.lower() else f"💪 Упражнения: {experience}"

    motivation = random_motivation()

    program_text = (
            f"{motivation}\n\n"
            f"🏆 ПЕРСОНАЛЬНАЯ ПРОГРАММА:\n"
            f"Уровень: {level}\n"
            f"Пол: {gender} | Вес: {weight}кг | Рост: {height}см | Возраст: {age}\n"
            f"Цель: {goal}\n"
            f"Ограничения: {diagnosis}\n"
            f"🔢 Калории/день: {int(caloric)}\n\n"
            f"👨‍⚕️ ЗАПРЕТЫ:\n" + "\n".join(restrictions) + "\n\n"
                                                           f"🍏 ПИТАНИЕ:\n{food_tips}\n\n"
                                                           f"💡 РЕКОМЕНДАЦИЯ:\n{ex_tips}\n\n"
                                                           f"📅 НЕДЕЛЯ:\n"
                                                           f"Пн: Силовая\nВт: Кардио\nСр: Отдых\nЧт: Спина+Пресс\n"
                                                           f"Пт: Ноги\nСб: Кардио+Функционал\nВс: Восстановление"
    )

    await message.answer(program_text)


@dp.message(F.text == "📈 Мой прогресс")
async def report_handler(message: types.Message):
    user_id = message.from_user.id
    log_activity(user_id, "report")
    week = week_dates()
    progress = load_progress(user_id)
    habits = load_habit(user_id)

    txt = "📊 ПРОГРЕСС ЗА НЕДЕЛЮ:\n\n"
    for day in week:
        txt += f"📅 {day}: "
        txt += f"{progress.get(day, '—')}"
        if day in habits and habits[day]:
            txt += " | " + ", ".join([h.replace('✅ ', '') for h in habits[day]])
        txt += "\n"

    await message.answer(txt)


@dp.message(F.text == "🗓️ Расписание")
async def schedule_handler(message: types.Message, state: FSMContext):
    log_activity(message.from_user.id, "schedule")
    await message.answer("Введи день недели (пн, вт, ср и т.д.):", reply_markup=ReplyKeyboardRemove())
    await state.set_state(ScheduleStates.wait_day)


@dp.message(ScheduleStates.wait_day)
async def schedule_day(message: types.Message, state: FSMContext):
    await state.update_data(schedule_day=message.text)
    await message.answer("Введи время (ЧЧ:ММ):")
    await state.set_state(ScheduleStates.wait_time)


@dp.message(ScheduleStates.wait_time)
async def schedule_time(message: types.Message, state: FSMContext):
    state_data = await state.get_data()
    weekday = state_data.get("schedule_day", "")
    time_str = message.text
    save_schedule(message.from_user.id, weekday, time_str)
    log_activity(message.from_user.id, f"schedule_set: {weekday} {time_str}")
    await message.answer(f"✅ Готово! Тренировка в {weekday} {time_str}", reply_markup=main_keyboard)
    await state.clear()


@dp.message()
async def catch_all(message: types.Message):
    log_activity(message.from_user.id, f"unknown: {message.text}")
    await message.answer("Я понимаю только кнопки меню. Используй /start для главного меню.",
                         reply_markup=main_keyboard)


async def main():
    print("✅ Бот запущен...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    import asyncio

    asyncio.run(main())
