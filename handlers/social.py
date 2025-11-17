from aiogram import Router, types, F
from aiogram.fsm.context import FSMContext

from database import db
from llm import llm
from states import UserStates
from keyboards import main_keyboard, social_platforms_keyboard, exit_keyboard, social_goal_keyboard, cta_keyboard, \
    tone_keyboard
from config.messages import msg_manager
import logging

logger = logging.getLogger(__name__)

social_router = Router()


@social_router.message(F.text == "📱 Пост для соцсетей")
async def social_media_post_start(message: types.Message, state: FSMContext):
    """Начало генерации поста для соцсетей"""
    logger.info(f"Пользователь {message.from_user.id} начал создание поста")
    await message.answer(
        msg_manager.get_bot_message('social', 'start'),
        reply_markup=social_platforms_keyboard()
    )
    await state.set_state(UserStates.waiting_social_platform)


@social_router.message(UserStates.waiting_social_platform)
async def process_social_platform(message: types.Message, state: FSMContext):
    """Обработка выбора соцсети"""
    logger.info(f"Пользователь выбрал платформу: {message.text}")

    if message.text not in ["Телеграм", "Инстаграм", "ВКонтакте", "Без формата"]:
        await message.answer(
            msg_manager.get_bot_message('common', 'invalid_choice'),
            reply_markup=social_platforms_keyboard()
        )
        return

    await state.update_data(platform=message.text)  # Изменено с social_platform на platform

    await message.answer(
        msg_manager.get_bot_message('social', 'platform'),
        reply_markup=social_goal_keyboard()
    )
    await state.set_state(UserStates.waiting_social_goal)


@social_router.message(UserStates.waiting_social_goal)
async def process_social_goal(message: types.Message, state: FSMContext):
    """Обработка выбора цели поста"""
    logger.info(f"Пользователь выбрал цель: {message.text}")

    valid_goals = ["Продажа товара/услуги", "Привлечение подписчиков", "Узнаваемость бренда", "Вовлечение",
                   "Информирование о новости/акции"]
    if message.text not in valid_goals:
        await message.answer(
            msg_manager.get_bot_message('common', 'invalid_choice'),
            reply_markup=social_goal_keyboard()
        )
        return

    await state.update_data(goal=message.text)  # Изменено с social_goal на goal

    await message.answer(
        msg_manager.get_bot_message('social', 'goal'),
        reply_markup=cta_keyboard()
    )
    await state.set_state(UserStates.waiting_social_cta)


@social_router.message(UserStates.waiting_social_cta)
async def process_social_cta(message: types.Message, state: FSMContext):
    """Обработка выбора призыва к действию"""
    logger.info(f"Пользователь выбрал CTA: {message.text}")

    # Сохраняем CTA
    await state.update_data(cta=message.text)  # Изменено с social_cta на cta

    await message.answer(
        msg_manager.get_bot_message('social', 'cta'),
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_social_message)


@social_router.message(UserStates.waiting_social_message)
async def process_social_message(message: types.Message, state: FSMContext):
    """Обработка ключевого сообщения поста"""
    logger.info(f"Пользователь ввел сообщение: {message.text}")
    await state.update_data(message=message.text)  # Изменено с social_message на message

    await message.answer(
        msg_manager.get_bot_message('social', 'message'),
        reply_markup=tone_keyboard()
    )
    await state.set_state(UserStates.waiting_social_tone)


@social_router.message(UserStates.waiting_social_tone)
async def process_social_tone(message: types.Message, state: FSMContext):
    """Обработка выбора тона общения"""
    logger.info(f"Пользователь выбрал тон: {message.text}")

    valid_tones = ["Деловой и экспертный", "Дружеский и неформальный", "Вдохновляющий и мотивирующий",
                   "Юмористический и легкий", "Срочный и новостной"]
    if message.text not in valid_tones:
        await message.answer(
            msg_manager.get_bot_message('common', 'invalid_choice'),
            reply_markup=tone_keyboard()
        )
        return

    await state.update_data(tone=message.text)  # Изменено с social_tone на tone

    await message.answer(
        msg_manager.get_bot_message('social', 'tone'),
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_social_details)


@social_router.message(UserStates.waiting_social_details)
async def process_social_details(message: types.Message, state: FSMContext):
    """Обработка особых деталей и генерация поста"""
    logger.info(f"Пользователь ввел детали: {message.text}")
    await state.update_data(details=message.text)  # Изменено с social_details на details

    # Собираем все данные
    data = await state.get_data()
    business_info = db.get_user_business(message.from_user.id)

    logger.info(f"Собранные данные для поста: {data}")

    await message.answer(msg_manager.get_bot_message('social', 'generating'))

    try:
        # Передаем все собранные данные в LLM
        response = await llm.generate_social_post_detailed(data, business_info)
        logger.info(f"Ответ от LLM получен, длина: {len(response)}")

        db.save_conversation(message.from_user.id, f"Запрос поста для {data.get('platform', 'соцсети')}", response)

        platform_name = data.get('platform', 'соцсети')
        await message.answer(
            f"📱 **Пост для {platform_name}:**\n\n{response}",
            reply_markup=main_keyboard()
        )
    except Exception as e:
        logger.error(f"Ошибка при генерации поста: {e}")
        await message.answer(
            "❌ Произошла ошибка при генерации поста. Пожалуйста, попробуйте позже.",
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

