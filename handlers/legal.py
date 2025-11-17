from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext

from database import db
from llm import llm
from states import UserStates
from keyboards import main_keyboard, exit_keyboard, legal_categories_keyboard

legal_router = Router()


@legal_router.message(F.text == "⚖️ Юридический вопрос")
async def legal_advice_start(message: types.Message, state: FSMContext):
    """Начало юридической консультации"""
    await message.answer("⚖️ Выберите направление юридического вопроса:", reply_markup=legal_categories_keyboard())
    await state.set_state(UserStates.waiting_legal_category)


@legal_router.message(UserStates.waiting_legal_category)
async def process_legal_category(message: types.Message, state: FSMContext):
    """Обработка выбора юридической категории"""
    legal_categories = [
        "Регистрация бизнеса", "Налоги и отчетность", "Договоры и сделки",
        "Трудовые отношения", "Споры и претензии", "Проверки",
        "Интеллектуальная собственность", "Другое"
    ]

    if message.text not in legal_categories:
        await message.answer("Пожалуйста, выберите категорию из предложенных вариантов:",
                             reply_markup=legal_categories_keyboard())
        return

    await state.update_data(legal_category=message.text)

    await message.answer(
        f"⚖️ Задайте ваш вопрос по теме '{message.text}':",
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_legal_question_detailed)


@legal_router.message(UserStates.waiting_legal_question_detailed)
async def process_legal_question_detailed(message: types.Message, state: FSMContext):
    """Обработка детального юридического вопроса"""
    question = message.text
    data = await state.get_data()
    legal_category = data.get('legal_category', 'Другое')
    business_info = db.get_user_business(message.from_user.id)

    await message.answer("⚖️ Ищу ответ на юридический вопрос...")

    response = await llm.ask_legal_question(question, legal_category, business_info)
    db.save_conversation(message.from_user.id, f"Юридический вопрос ({legal_category}): {question}", response)

    await message.answer(f"⚖️ **Ответ ({legal_category}):**\n\n{response}", reply_markup=main_keyboard())
    await state.clear()

