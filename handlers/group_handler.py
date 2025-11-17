from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from database import db
from llm import llm
from keyboards import main_keyboard

group_router = Router()


@group_router.message(Command("start", "help"))
async def handle_group_start(message: types.Message):
    """Приветствие в группе"""

    welcome_text = """
🤖 *Бизнес-помощник для предпринимателей*

Я могу помочь с анализом финансов, созданием постов для соцсетей, юридическими вопросами и многим другим!

*Доступные команды в группе:*

📊 */finance* - Финансовый анализ
📱 */social* - Создать пост для соцсетей  
⚖️ */legal* - Юридическая консультация
📝 */contract* - Договор оказания услуг
💡 */ideas* - Бизнес-идеи
ℹ️ */about* - Информация о боте

*Пример использования:*
*/finance* - запустить финансовый анализ
*/legal налоги* - задать юридический вопрос

Все функции работают прямо здесь в группе!
"""

    await message.reply(welcome_text, parse_mode="Markdown")


@group_router.message(Command("finance"))
async def finance_in_group(message: types.Message, state: FSMContext):
    """Финансовый анализ в группе"""
    user_id = message.from_user.id

    # Проверяем, есть ли информация о бизнесе пользователя
    business_info = db.get_user_business(user_id)

    if not business_info:
        await message.reply(
            "📊 *Финансовый анализ*\n\n"
            "Для использования этой функции нужно сначала настроить профиль бизнеса.\n\n"
            "Отправьте мне команду /start в личных сообщениях чтобы настроить профиль.",
            parse_mode="Markdown"
        )
        return

    await message.reply(
        "📊 *Финансовый анализ*\n\n"
        "Для детального финансового анализа мне нужно собрать некоторую информацию.\n\n"
        "Отправьте мне в личных сообщениях команду /finance для полного анализа с персональными рекомендациями.",
        parse_mode="Markdown"
    )


@group_router.message(Command("social"))
async def social_in_group(message: types.Message):
    """Создание поста для соцсетей в группе"""

    await message.reply(
        "📱 *Создание поста для соцсетей*\n\n"
        "Я могу создать креативный пост для:\n"
        "• Telegram\n• Instagram\n• ВКонтакте\n\n"
        "Для этого мне нужно узнать детали:\n"
        "• Цель поста\n• Ключевое сообщение\n• Тон общения\n\n"
        "Отправьте мне команду /start в личных сообщениях чтобы создать пост.",
        parse_mode="Markdown"
    )


@group_router.message(Command("legal"))
async def legal_in_group(message: types.Message):
    """Юридическая консультация в группе"""
    command_parts = message.text.split()

    if len(command_parts) > 1:
        # Если вопрос указан сразу в команде
        question = ' '.join(command_parts[1:])

        await message.reply(
            f"⚖️ *Юридическая консультация*\n\n"
            f"Ваш вопрос: *{question}*\n\n"
            f"Обрабатываю запрос...",
            parse_mode="Markdown"
        )

        # Получаем информацию о бизнесе пользователя
        business_info = db.get_user_business(message.from_user.id)

        # Генерируем ответ через LLM
        response = await llm.ask_legal_question(question, "Другое", business_info)

        # Сохраняем в историю
        db.save_conversation(message.from_user.id, f"Юридический вопрос (группа): {question}", response)

        # Отправляем ответ (ограничиваем длину для группы)
        if len(response) > 1000:
            response = response[:1000] + "...\n\n💡 *Для полного ответа отправьте вопрос в личных сообщениях*"

        await message.reply(f"⚖️ *Ответ на ваш вопрос:*\n\n{response}", parse_mode="Markdown")
    else:
        await message.reply(
            "⚖️ *Юридическая консультация*\n\n"
            "Задайте свой юридический вопрос сразу после команды:\n"
            "*/legal ваш вопрос*\n\n"
            "*Пример:*\n"
            "`/legal какие налоги платит ИП`\n"
            "`/legal как составить договор`\n\n"
            "Я отвечу прямо здесь в группе!",
            parse_mode="Markdown"
        )


@group_router.message(Command("contract"))
async def contract_in_group(message: types.Message):
    """Договор оказания услуг в группе"""

    await message.reply(
        "📝 *Договор оказания услуг*\n\n"
        "Сгенерирую для вас профессиональный шаблон договора оказания услуг, соответствующий российскому законодательству.\n\n"
        "Договор будет включать все необходимые разделы:\n"
        "• Предмет договора\n• Права и обязанности сторон\n• Стоимость услуг\n• Ответственность\n• Конфиденциальность\n\n"
        "Отправьте мне команду /start в личных сообщениях чтобы получить полный договор.",
        parse_mode="Markdown"
    )


@group_router.message(Command("ideas"))
async def ideas_in_group(message: types.Message):
    """Бизнес-идеи в группе"""
    user_id = message.from_user.id
    business_info = db.get_user_business(user_id)

    if not business_info:
        await message.reply(
            "💡 *Бизнес-идеи*\n\n"
            "Для генерации персонализированных бизнес-идей нужно сначала настроить профиль бизнеса.\n\n"
            "Отправьте мне команду /start в личных сообщениях чтобы настроить профиль.",
            parse_mode="Markdown"
        )
        return

    await message.reply(
        "💡 *Генерация бизнес-идей*\n\n"
        "Сгенерирую для вас 3 практические идеи для развития бизнеса на основе вашего профиля.\n\n"
        "Обрабатываю запрос...",
        parse_mode="Markdown"
    )

    # Генерируем идеи через LLM
    response = await llm.generate_business_ideas(business_info)

    # Сохраняем в историю
    db.save_conversation(user_id, "Запрос бизнес-идей (группа)", response)

    # Отправляем ответ (ограничиваем длину для группы)
    if len(response) > 1500:
        response = response[:1500] + "...\n\n💡 *Для полного списка идей отправьте команду в личных сообщениях*"

    await message.reply(f"💡 *Бизнес-идеи для вас:*\n\n{response}", parse_mode="Markdown")


@group_router.message(Command("about"))
async def about_in_group(message: types.Message):
    """Информация о боте в группе"""
    bot_info = await message.bot.get_me()

    about_text = f"""
👋 *О боте {bot_info.first_name}*

Я - AI-помощник для владельцев малого бизнеса в России. Использую современные языковые модели для помощи предпринимателям.

*Что я умею:*

📊 *Финансовый анализ* - анализ выручки, расходов, рентабельности
📱 *Посты для соцсетей* - креативные посты для разных платформ
⚖️ *Юридические консультации* - ответы на правовые вопросы
📝 *Договоры* - шаблоны договора оказания услуг
💡 *Бизнес-идеи* - практические советы по развитию

*Как использовать в группе:*
Просто отправьте одну из команд:
/finance, /social, /legal, /contract, /ideas

*Технологии:*
• AI на базе Ollama + Llama 3
• Адаптация под российский бизнес
• Персонализация под ваш профиль

Добавлен в эту группу для удобства всех участников!
"""

    await message.reply(about_text, parse_mode="Markdown")


@group_router.message(Command("menu"))
async def menu_in_group(message: types.Message):
    """Главное меню в группе"""
    menu_text = """
🎯 *Главное меню бизнес-помощника*

Выберите нужную функцию:

📊 */finance* - Финансовый анализ
Анализ выручки, расходов, рентабельности

📱 */social* - Пост для соцсетей
Создание контента для Telegram, Instagram, ВК

⚖️ */legal [вопрос]* - Юридическая консультация
Ответы на правовые вопросы бизнеса

📝 */contract* - Договор оказания услуг
Профессиональный шаблон договора

💡 */ideas* - Бизнес-идеи
Персонализированные идеи для развития

ℹ️ */about* - Информация о боте
👋 */help* - Помощь и инструкции

*Примеры:*
`/legal какие документы нужны для ИП`
`/finance` - запустить финансовый анализ
"""

    await message.reply(menu_text, parse_mode="Markdown")


# Обработчик упоминаний бота
@group_router.message(F.text.contains("@"))
async def handle_mentions(message: types.Message):
    """Обработка упоминаний бота в группе"""
    bot_username = (await message.bot.get_me()).username

    if f"@{bot_username}" in message.text:
        await message.reply(
            f"👋 @{message.from_user.username}, я здесь! Используйте команды для работы:\n\n"
            "📊 /finance - Финансовый анализ\n"
            "📱 /social - Посты для соцсетей\n"
            "⚖️ /legal - Юридические вопросы\n"
            "📝 /contract - Договор услуг\n"
            "💡 /ideas - Бизнес-идеи\n"
            "📋 /menu - Все команды"
        )

