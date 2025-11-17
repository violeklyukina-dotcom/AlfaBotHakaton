from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext

from database import db
from llm import llm
from states import UserStates
from keyboards import main_keyboard, social_platforms_keyboard, exit_keyboard, social_goal_keyboard, cta_keyboard, tone_keyboard
from config.messages import msg_manager

social_router = Router()


@social_router.message(F.text == "📱 Пост для соцсетей")
async def social_media_post_start(message: types.Message, state: FSMContext):
    """Начало генерации поста для соцсетей"""
    await message.answer(
        msg_manager.get_bot_message('social', 'start'),
        reply_markup=social_platforms_keyboard()
    )
    await state.set_state(UserStates.waiting_social_platform)


@social_router.message(UserStates.waiting_social_platform)
async def process_social_platform(message: types.Message, state: FSMContext):
    """Обработка выбора соцсети"""
    if message.text not in ["Телеграм", "Инстаграм", "ВКонтакте", "Без формата"]:
        await message.answer(
            msg_manager.get_bot_message('common', 'invalid_choice'),
            reply_markup=social_platforms_keyboard()
        )
        return

    await state.update_data(social_platform=message.text)

    await message.answer(
        msg_manager.get_bot_message('social', 'platform'),
        reply_markup=social_goal_keyboard()
    )
    await state.set_state(UserStates.waiting_social_goal)


@social_router.message(UserStates.waiting_social_goal)
async def process_social_goal(message: types.Message, state: FSMContext):
    """Обработка выбора цели поста"""
    valid_goals = ["Продажа товара/услуги", "Привлечение подписчиков", "Узнаваемость бренда", "Вовлечение", "Информирование о новости/акции"]
    if message.text not in valid_goals:
        await message.answer(
            msg_manager.get_bot_message('common', 'invalid_choice'),
            reply_markup=social_goal_keyboard()
        )
        return

    await state.update_data(social_goal=message.text)
    await message.answer(
        msg_manager.get_bot_message('social', 'goal'),
        reply_markup=cta_keyboard()
    )
    await state.set_state(UserStates.waiting_social_cta)


@social_router.message(UserStates.waiting_social_cta)
async def process_social_cta(message: types.Message, state: FSMContext):
    """Обработка выбора призыва к действию"""
    # Если пользователь выбирает "Другой", мы ожидаем текстовый ввод, а не проверяем по списку
    data = await state.get_data()
    if data.get('social_cta') != "Другой":  # Проверяем, что это не уже сохраненный "Другой"
        common_ctas = ["Перейдите по ссылке в профиль", "Закажите сейчас / Узнайте цену",
                       "Напишите 'Хочу' в комментарии", "Ответьте на вопрос ниже", "Сохраните пост, чтобы не потерять",
                       "Другой"]
        if message.text not in common_ctas:
            await message.answer(
                "Пожалуйста, выберите CTA из предложенных вариантов или напишите свой:",
                reply_markup=cta_keyboard()
            )
            return

    # Если выбран "Другой", мы уже получили кастомный CTA от пользователя на предыдущем шаге
    if message.text != "Другой":
        await state.update_data(social_cta=message.text)

    await message.answer(
        msg_manager.get_bot_message('social', 'cta'),
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_social_message)


@social_router.message(UserStates.waiting_social_cta)
async def process_social_cta_custom(message: types.Message, state: FSMContext):
    """Обработка кастомного CTA (если пользователь выбрал 'Другой')"""
    # Это состояние сработает, если состояние все еще waiting_social_cta, но текст не из списка (т.е. пользователь ввел свой вариант после выбора "Другой")
    await state.update_data(social_cta=message.text)
    await message.answer(
        msg_manager.get_bot_message('social', 'cta'),
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_social_message)


@social_router.message(UserStates.waiting_social_message)
async def process_social_message(message: types.Message, state: FSMContext):
    """Обработка ключевого сообщения поста"""
    await state.update_data(social_message=message.text)
    await message.answer(
        msg_manager.get_bot_message('social', 'message'),
        reply_markup=tone_keyboard()
    )
    await state.set_state(UserStates.waiting_social_tone)


@social_router.message(UserStates.waiting_social_tone)
async def process_social_tone(message: types.Message, state: FSMContext):
    """Обработка выбора тона общения"""
    valid_tones = ["Деловой и экспертный", "Дружеский и неформальный", "Вдохновляющий и мотивирующий",
                   "Юмористический и легкий", "Срочный и новостной"]
    if message.text not in valid_tones:
        await message.answer(
            msg_manager.get_bot_message('common', 'invalid_choice'),
            reply_markup=tone_keyboard()
        )
        return

    await state.update_data(social_tone=message.text)
    await message.answer(
        msg_manager.get_bot_message('social', 'tone'),
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_social_details)


@social_router.message(UserStates.waiting_social_details)
async def process_social_details(message: types.Message, state: FSMContext):
    """Обработка особых деталей и генерация поста"""
    await state.update_data(social_details=message.text)

    # Собираем все данные
    data = await state.get_data()
    business_info = db.get_user_business(message.from_user.id)

    await message.answer(msg_manager.get_bot_message('social', 'generating'))

    # Передаем все собранные данные в LLM
    response = await llm.generate_social_post_detailed(data, business_info)
    db.save_conversation(message.from_user.id, f"Запрос поста для {data.get('social_platform')} (Детальный)", response)

    platform_name = data.get('social_platform', 'соцсети')
    await message.answer(
        f"📱 **Пост для {platform_name}:**\n\n{response}",
        reply_markup=main_keyboard()
    )
    await state.clear()


@social_router.message(F.text == "🚪 Выйти в главное меню")
async def exit_to_main_menu(message: types.Message, state: FSMContext):
    """Выход в главное меню из любого состояния соцсетей"""
    await state.clear()
    await message.answer(
        msg_manager.get_bot_message('common', 'exit_menu'),
        reply_markup=main_keyboard()
    )

