import os
import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import BotCommand
from dotenv import load_dotenv

from database import db
from llm import llm
from handlers.start import start_router
from handlers.finance import finance_router
from handlers.social import social_router
from handlers.legal import legal_router
from handlers.general import general_router
from handlers.group_handler import group_router

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Загрузка переменных окружения
load_dotenv()

# Инициализация бота
bot = Bot(token=os.getenv('BOT_TOKEN'))
dp = Dispatcher(storage=MemoryStorage())

# Регистрация роутеров
dp.include_router(start_router)
dp.include_router(finance_router)
dp.include_router(social_router)
dp.include_router(legal_router)
dp.include_router(general_router)
dp.include_router(group_router)

async def set_bot_commands():
    """Установка команд бота"""
    commands = [
        BotCommand(command="start", description="Запустить бота"),
        BotCommand(command="help", description="Помощь и команды"),
        BotCommand(command="menu", description="Главное меню"),
        BotCommand(command="finance", description="Финансовый анализ"),
        BotCommand(command="social", description="Пост для соцсетей"),
        BotCommand(command="legal", description="Юридическая консультация"),
        BotCommand(command="contract", description="Договор оказания услуг"),
        BotCommand(command="ideas", description="Бизнес-идеи"),
        BotCommand(command="about", description="О боте"),
    ]
    await bot.set_my_commands(commands)

# Запуск бота
async def main():
    logger.info("🚀 Бот запускается...")
    print("📋 Проверка конфигурации:")
    print(f"   1. Ollama URL: {os.getenv('OLLAMA_URL', 'http://89.179.126.41:56555')}")
    print(f"   2. Модель: {os.getenv('MODEL_NAME', 'llama3:8b-instruct-q4_K_M')}")
    print(f"   3. Токен бота: {'✅ Указан' if os.getenv('BOT_TOKEN') else '❌ Отсутствует'}")
    print("\n✅ Бот готов к работе!")

    try:
        await set_bot_commands()
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Ошибка при запуске бота: {e}")
    finally:
        await llm.close()

if __name__ == "__main__":
    asyncio.run(main())

