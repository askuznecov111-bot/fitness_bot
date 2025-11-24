from aiogram import types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from config import GOALS, DIAGNOSES, EXPERIENCES

class Profile(StatesGroup):
    level = State()
    gender = State()
    weight = State()
    height = State()
    age = State()
    goal = State()
    diagnosis = State()
    experience = State()

kb_gender = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="Мужской"), KeyboardButton(text="Женский")]],
    resize_keyboard=True, input_field_placeholder="Выбери пол"
)
kb_goal = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text=goal)] for goal in GOALS],
    resize_keyboard=True, input_field_placeholder="Цель"
)
kb_diag = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text=dg)] for dg in DIAGNOSES],
    resize_keyboard=True, input_field_placeholder="Ограничения"
)
kb_experience = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text=e)] for e in EXPERIENCES],
    resize_keyboard=True, input_field_placeholder="Умеешь выполнять"
)

async def start_survey(message: types.Message, state: FSMContext):
    from main import log_activity
    log_activity(message.from_user.id, "start_survey")
    await state.update_data(level=message.text)
    await message.answer("Укажи свой пол:", reply_markup=kb_gender)
    await state.set_state(Profile.gender)

async def survey_gender(message: types.Message, state: FSMContext):
    await state.update_data(gender=message.text)
    await message.answer("Введи свой вес в кг (только число):", reply_markup=ReplyKeyboardRemove())
    await state.set_state(Profile.weight)

async def gender_invalid(message: types.Message, state: FSMContext):
    await message.answer("Используй кнопки! Укажи свой пол:")

async def process_weight(message: types.Message, state: FSMContext):
    if not message.text.isdigit() or not (30 <= int(message.text) <= 300):
        await message.answer("Пожалуйста, введи реальный вес (от 30 до 300)")
        return
    await state.update_data(weight=int(message.text))
    await state.set_state(Profile.height)
    await message.answer("Теперь твой рост в см (например, 175):")

async def process_height(message: types.Message, state: FSMContext):
    if not message.text.isdigit() or not (100 <= int(message.text) <= 250):
        await message.answer("Рост должен быть числом от 100 до 250!")
        return
    await state.update_data(height=int(message.text))
    await state.set_state(Profile.age)
    await message.answer("Твой возраст (от 10 до 100):")

async def process_age(message: types.Message, state: FSMContext):
    if not message.text.isdigit() or not (10 <= int(message.text) <= 100):
        await message.answer("Возраст — только число (от 10 до 100)")
        return
    await state.update_data(age=int(message.text))
    await state.set_state(Profile.goal)
    await message.answer("Какая твоя основная цель?", reply_markup=kb_goal)

async def process_goal(message: types.Message, state: FSMContext):
    await state.update_data(goal=message.text)
    await message.answer("Есть ли ограничения или диагнозы?", reply_markup=kb_diag)
    await state.set_state(Profile.diagnosis)

async def goal_invalid(message: types.Message, state: FSMContext):
    await message.answer("Используй кнопки для выбора цели!", reply_markup=kb_goal)

async def process_diag(message: types.Message, state: FSMContext):
    await state.update_data(diagnosis=message.text)
    await message.answer(
        "Какие упражнения ты умеешь выполнять или пробовал?\n"
        "Выбери все подходящие по очереди, либо 'Ничего из списка'.",
        reply_markup=kb_experience
    )
    await state.set_state(Profile.experience)

async def diag_invalid(message: types.Message, state: FSMContext):
    await message.answer("Выбери кнопкой диагноз/ограничение!")

async def process_experience(message: types.Message, state: FSMContext):
    cur_data = await state.get_data()
    old_ex = cur_data.get("experience", "")
    experience = old_ex + ", " + message.text if old_ex else message.text
    await state.update_data(experience=experience)
    if "ничего" in message.text.lower() or len(experience.split(",")) >= 5:
        data = await state.get_data()
        from main import save_user_profile, log_activity
        save_user_profile(message.from_user.id, data)
        log_activity(message.from_user.id, "survey_completed")
        await message.answer(
            f"✅ Анкета завершена!\n"
            f"Уровень: {data['level']}, Пол: {data['gender']}\n"
            f"Вес: {data['weight']} кг, Рост: {data['height']} см, Возраст: {data['age']}\n"
            f"Цель: {data['goal']}, Ограничения: {data['diagnosis']}\n"
            f"Опыт: {data['experience']}\n\n"
            "Жми 📝 Получить программу!"
        )
        await state.clear()
    else:
        await message.answer("Ещё что-то умеешь? Если всё — нажми 'Ничего из списка'.")

async def exp_invalid(message: types.Message, state: FSMContext):
    await message.answer("Выбери упражнение кнопкой!")

def register_profile_handlers(dp):
    dp.message.register(start_survey, F.text.in_({"👶 Я новичок", "💪 Я опытный"}))
    dp.message.register(survey_gender, Profile.gender, F.text.casefold().in_({"мужской", "женский"}))
    dp.message.register(gender_invalid, Profile.gender)
    dp.message.register(process_weight, Profile.weight)
    dp.message.register(process_height, Profile.height)
    dp.message.register(process_age, Profile.age)
    dp.message.register(process_goal, Profile.goal, F.text.casefold().in_({goal.lower() for goal in GOALS}))
    dp.message.register(goal_invalid, Profile.goal)
    dp.message.register(process_diag, Profile.diagnosis, F.text.casefold().in_({dg.lower() for dg in DIAGNOSES}))
    dp.message.register(diag_invalid, Profile.diagnosis)
    dp.message.register(process_experience, Profile.experience, F.text.casefold().in_({e.lower() for e in EXPERIENCES}))
    dp.message.register(exp_invalid, Profile.experience)
