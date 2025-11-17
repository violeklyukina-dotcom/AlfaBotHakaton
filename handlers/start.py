# handlers/start.py
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext

from database import db
from states import UserStates
from keyboards import main_keyboard, exit_keyboard, business_type_keyboard, employee_count_keyboard, business_stage_keyboard
from config.messages import msg_manager

start_router = Router()


@start_router.message(Command("start"))
async def start_handler(message: types.Message, state: FSMContext):
    """Обработчик команды /start"""
    user_id = message.from_user.id

    business_info = db.get_user_business(user_id)

    if not business_info:
        await message.answer(
            msg_manager.get_bot_message('start', 'new_user'),
            reply_markup=types.ReplyKeyboardRemove()
        )
        await state.set_state(UserStates.waiting_user_name)
    else:
        await message.answer(
            msg_manager.get_bot_message('start', 'returning_user', business_info=business_info),
            reply_markup=main_keyboard()
        )

@start_router.message(UserStates.waiting_user_name)
async def process_user_name(message: types.Message, state: FSMContext):
    """Обработка имени пользователя"""
    await state.update_data(user_name=message.text)
    await message.answer(
        msg_manager.get_bot_message('registration', 'user_name', user_name=message.text),
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_business_description)

@start_router.message(UserStates.waiting_business_description)
async def process_business_description(message: types.Message, state: FSMContext):
    """Обработка описания бизнеса"""
    await state.update_data(business_description=message.text)
    await message.answer(
        msg_manager.get_bot_message('registration', 'business_description'),
        reply_markup=business_type_keyboard()
    )
    await state.set_state(UserStates.waiting_business_type)

@start_router.message(UserStates.waiting_business_type)
async def process_business_type(message: types.Message, state: FSMContext):
    """Обработка типа бизнеса"""
    valid_types = ["Услуги", "Розничная торговля", "Производство", "Интернет-бизнес", "Общественное питание", "Другое"]
    if message.text not in valid_types:
        await message.answer(
            msg_manager.get_bot_message('common', 'invalid_choice'),
            reply_markup=business_type_keyboard()
        )
        return

    await state.update_data(business_type=message.text)
    await message.answer(
        msg_manager.get_bot_message('registration', 'business_type'),
        reply_markup=employee_count_keyboard()
    )
    await state.set_state(UserStates.waiting_employee_count)

@start_router.message(UserStates.waiting_employee_count)
async def process_employee_count(message: types.Message, state: FSMContext):
    """Обработка количества сотрудников"""
    valid_counts = ["Только я", "2-5 человек", "6-15 человек", "16-50 человек", "Более 50 человек"]
    if message.text not in valid_counts:
        await message.answer(
            msg_manager.get_bot_message('common', 'invalid_choice'),
            reply_markup=employee_count_keyboard()
        )
        return

    await state.update_data(employee_count=message.text)
    await message.answer(
        msg_manager.get_bot_message('registration', 'employee_count'),
        reply_markup=business_stage_keyboard()
    )
    await state.set_state(UserStates.waiting_business_stage)

@start_router.message(UserStates.waiting_business_stage)
async def process_business_stage(message: types.Message, state: FSMContext):
    """Обработка стадии бизнеса"""
    valid_stages = ["Запуск (до 3 месяцев)", "Рост (3-12 месяцев)", "Стабильность (1-3 года)", "Расширение (более 3 лет)"]
    if message.text not in valid_stages:
        await message.answer(
            msg_manager.get_bot_message('common', 'invalid_choice'),
            reply_markup=business_stage_keyboard()
        )
        return

    await state.update_data(business_stage=message.text)
    await message.answer(
        msg_manager.get_bot_message('registration', 'business_stage'),
        reply_markup=exit_keyboard()
    )
    await state.set_state(UserStates.waiting_target_audience)

@start_router.message(UserStates.waiting_target_audience)
async def process_target_audience(message: types.Message, state: FSMContext):
    """Обработка целевой аудитории и завершение регистрации"""
    await state.update_data(target_audience=message.text)

    data = await state.get_data()

    @start_router.message(Command("start"))
    async def start_handler(message: types.Message, state: FSMContext):
        """Обработчик команды /start"""
        user_id = message.from_user.id

        # Проверяем, пришел ли пользователь из группы
        if len(message.text.split()) > 1:
            referral_source = message.text.split()[1]
            if referral_source in ["group", "group_ref"]:
                # Можно добавить логику для отслеживания рефералов из групп
                logger.info(f"Пользователь {user_id} пришел из группы")

        business_info = db.get_user_business(user_id)

        if not business_info:
            await message.answer(
                msg_manager.get_bot_message('start', 'new_user'),
                reply_markup=types.ReplyKeyboardRemove()
            )
            await state.set_state(UserStates.waiting_user_name)
        else:
            await message.answer(
                msg_manager.get_bot_message('start', 'returning_user', business_info=business_info),
                reply_markup=main_keyboard()
            )


    business_info = f"""
Владелец: {data.get('user_name', 'Не указано')}
Бизнес: {data.get('business_description', 'Не указано')}
Категория: {data.get('business_type', 'Не указано')}
Команда: {data.get('employee_count', 'Не указано')}
Стадия: {data.get('business_stage', 'Не указано')}
Целевая аудитория: {data.get('target_audience', 'Не указано')}
""".strip()

    db.save_user_business(
        user_id=message.from_user.id,
        username=message.from_user.username,
        business_info=business_info
    )

    await message.answer(
        msg_manager.get_bot_message('registration', 'completion', **data),
        reply_markup=main_keyboard()
    )
    await state.clear()

@start_router.message(F.text == "🚪 Выйти в главное меню")
async def exit_to_main_menu(message: types.Message, state: FSMContext):
    """Выход в главное меню"""
    await state.clear()
    await message.answer(
        msg_manager.get_bot_message('common', 'exit_menu'),
        reply_markup=main_keyboard()
    )

@start_router.message(Command("help"))
async def help_command(message: types.Message):
    """Обработчик команды /help"""
    help_text = """
🎯 *Доступные функции бота:*

• *Финансовый анализ* - Анализ выручки, расходов, рентабельности
• *Посты для соцсетей* - Креативные посты для Telegram, Instagram, ВК  
• *Юридические консультации* - Ответы на вопросы по правовым аспектам
• *Шаблоны документов* - Готовые формы договоров и документов
• *Бизнес-идеи* - Практические советы по развитию

💡 *Совет:* Используйте кнопки меню для навигации. Бот адаптирует ответы под ваш тип бизнеса.
"""
    await message.answer(help_text, parse_mode="Markdown", reply_markup=main_keyboard())

