from aiogram import types, F
import random
from config import MOTIVATION_LIST


def random_motivation():
    return random.choice(MOTIVATION_LIST)


async def help_handler(message: types.Message):
    from main import log_activity
    log_activity(message.from_user.id, "help")
    await message.answer(
        "ℹ️ Кратко:\n"
        "1. Пройди анкету, чтобы получить индивидуальный план.\n"
        "2. Каждый день отмечай тренировки и здоровые привычки — это формирует прогресс!\n"
        "3. Анализируй еду и веди дневник.\n"
        "❓ Вопросы? Просто напиши в меню."
    )


async def get_training_program(message: types.Message):
    from main import load_user_profile, log_activity
    user_profile = load_user_profile(message.from_user.id)
    log_activity(message.from_user.id, "get_program")
    motivation = random_motivation() if user_profile else ""
    if not user_profile:
        await message.answer("Сначала пройди анкету! Жми 👶 Я новичок или 💪 Я опытный.")
        return

    level = user_profile['level']
    gender = user_profile['gender']
    weight = user_profile['weight']
    height = user_profile['height']
    age = user_profile['age']
    goal = user_profile['goal']
    diagnosis = user_profile['diagnosis']
    experience = user_profile['experience']

    if gender.lower().startswith("м"):
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    caloric_target = bmr * (1.6 if "опытный" in level.lower() else 1.4)
    if goal == "Похудение":
        caloric_target *= 0.8
    elif goal == "Набор массы":
        caloric_target *= 1.15

    restrictions = []
    if "спине" in diagnosis.lower():
        restrictions.append("- Исключи осевые нагрузки, избегай становой тяги.")
    if "сустав" in diagnosis.lower() or "колени" in diagnosis.lower():
        restrictions.append("- Не делай глубокие приседания и прыжки.")
    if "гипертония" in diagnosis.lower():
        restrictions.append("- Избегай упражнений с задержкой дыхания.")
    if not restrictions:
        restrictions.append("- Ограничений нет. Программа сбалансирована!")

    food_tips = ""
    if goal == "Похудение":
        food_tips = ("Питайся часто, небольшими порциями, добавь клетчатку, убавь быстрые углеводы, "
                     "не пропускай завтрак! Пей воду. Ограничь сладкое и фастфуд.")
    elif goal == "Набор массы":
        food_tips = ("Добавь больше белка и сложных углеводов; принимай еду сразу после тренировки; "
                     "не бойся орехов и масел. Не ешь до отвала — лучше часто и умеренно.")
    else:
        food_tips = ("Соблюдай режим, следи за БЖУ, добавляй овощи и фрукты.")

    ex_tips = ("Нужно учиться технике с нуля, стартуй с базового комплекса.") \
        if "ничего" in experience.lower() else \
        ("Включу эффективные упражнения, которые знакомы тебе: " + experience)

    program_text = (
            f"{motivation}\n\n"
            f"🏆 Индивидуальная программа:\n"
            f"Уровень: {level}, Пол: {gender}\n"
            f"Вес: {weight} кг, Рост: {height} см, Возраст: {age} лет\n"
            f"Цель: {goal}, Ограничения: {diagnosis}\n"
            f"Опыт: {experience}\n"
            f"🔢 Ккал/день: {int(caloric_target)}\n"
            f"👨‍⚕️ Ограничения:\n" + "\n".join(restrictions) + "\n"
                                                               f"🍏 Питание: {food_tips}\n"
                                                               f"💡 Советы: {ex_tips}\n\n"
                                                               f"Тренировочная неделя:\n"
                                                               "1️⃣ Адаптация/суставная разминка\n"
                                                               "2️⃣ Кардио 20–30 мин\n"
                                                               "3️⃣ Упражнения на спину/пресс с учетом ограничений\n"
                                                               "4️⃣ Отдых (прогулка, растяжка, массаж)\n"
                                                               "5️⃣ Функциональный комплекс\n"
                                                               "6️⃣ Легкое кардио, плавание или йога\n"
                                                               "7️⃣ Восстановление, сон, режим питания\n\n"
                                                               "⚡ Слушай организм, двигайся с удовольствием!"
    )

    await message.answer(program_text)


def register_program_handlers(dp):
    dp.message.register(help_handler, F.text == "ℹ️ Помощь")
    dp.message.register(get_training_program, F.text == "📝 Получить программу")
