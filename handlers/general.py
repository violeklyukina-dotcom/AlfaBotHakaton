from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext

from database import db
from llm import llm
from keyboards import main_keyboard

general_router = Router()

@general_router.message(F.text == "📝 Договор оказания услуг")
async def generate_service_agreement(message: types.Message):
    """Генерация договора оказания услуг"""
    business_info = db.get_user_business(message.from_user.id)
    await message.answer("📄 Генерирую договор оказания услуг...")
    response = await llm.generate_service_agreement(business_info)
    db.save_conversation(message.from_user.id, "Запрос договора оказания услуг", response)
    await message.answer(f"📝 **Договор оказания услуг:**\n\n{response}", reply_markup=main_keyboard())

@general_router.message(F.text == "💡 Идеи для бизнеса")
async def business_ideas(message: types.Message):
    """Генерация идей для бизнеса"""
    business_info = db.get_user_business(message.from_user.id)
    await message.answer("💡 Генерирую практические идеи...")
    response = await llm.generate_business_ideas(business_info)
    db.save_conversation(message.from_user.id, "Запрос идей для бизнеса", response)
    await message.answer(f"💡 **Идеи для развития:**\n\n{response}", reply_markup=main_keyboard())

@general_router.message(F.text)
async def general_question(message: types.Message):
    """Обработка общих вопросов"""
    user_text = message.text
    business_info = db.get_user_business(message.from_user.id)
    await message.answer("🤔 Думаю над ответом...")
    response = await llm.ask_llm_fast(user_text, business_info)
    db.save_conversation(message.from_user.id, user_text, response)
    await message.answer(response, reply_markup=main_keyboard())
