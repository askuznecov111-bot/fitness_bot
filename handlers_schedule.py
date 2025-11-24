from aiogram import types, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import os, json

class ScheduleStates(StatesGroup):
    wait_day = State()
    wait_time = State()

def save_schedule(user_id, weekday, time_str):
    path = os.path.join('user_data', f"schedule_{user_id}.json")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    else:
        data = {}
    data[weekday] = time_str
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

async def set_training_day(message: types.Message, state: FSMContext):
    from main import log_activity
    log_activity(message.from_user.id, "set_schedule")
    await message.answer("Введите день недели для тренировки (например: понедельник, вторник, среда):")
    await state.set_state(ScheduleStates.wait_day)

async def process_training_day(message: types.Message, state: FSMContext):
    await state.update_data(schedule_weekday=message.text)
    await message.answer("В какое время? (например: 19:00)")
    await state.set_state(ScheduleStates.wait_time)

async def process_training_time(message: types.Message, state: FSMContext):
    state_data = await state.get_data()
    weekday = state_data.get("schedule_weekday", "")
    time_str = message.text
    save_schedule(message.from_user.id, weekday, time_str)
    from main import log_activity
    log_activity(message.from_user.id, f"schedule_set: {weekday} at {time_str}")
    await message.answer(f"✅ Готово! Я буду напоминать тебе о тренировке каждый {weekday} в {time_str}.")
    await state.clear()

def register_schedule_handlers(dp):
    dp.message.register(set_training_day, F.text == "🗓️ Запланировать тренировку")
    dp.message.register(process_training_day, ScheduleStates.wait_day)
    dp.message.register(process_training_time, ScheduleStates.wait_time)
