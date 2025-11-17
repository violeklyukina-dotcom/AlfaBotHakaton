# tests/test_handlers.py
import pytest
import sys
import os

# Добавляем корневую директорию в путь для импортов
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import AsyncMock, patch, MagicMock
from aiogram import types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

from states import UserStates


class TestHandlers:
    @pytest.fixture
    def fsm_context(self):
        """Фикстура для FSM контекста"""
        storage = MemoryStorage()
        # Создаем FSMContext с ключом
        return FSMContext(storage=storage, key="test_key")

    @pytest.fixture
    def mock_database(self):
        """Фикстура для мока базы данных"""
        db = MagicMock()
        db.get_user_business.return_value = None
        db.save_user_business.return_value = True
        db.save_conversation.return_value = True
        return db

    @pytest.mark.asyncio
    async def test_start_handler_new_user(self, mock_database, fsm_context):
        """Тест обработчика /start для нового пользователя"""
        # Патчим зависимости перед импортом обработчика
        with patch('handlers.start.db', mock_database):
            from handlers.start import start_handler

            message = AsyncMock(spec=types.Message)
            message.from_user.id = 123
            message.from_user.username = "test_user"

            mock_database.get_user_business.return_value = None

            await start_handler(message, fsm_context)

            # Проверяем, что отправлено приветственное сообщение
            message.answer.assert_called_once()
            # Проверяем, что состояние установлено
            state = await fsm_context.get_state()
            assert state == UserStates.waiting_user_name

    @pytest.mark.asyncio
    async def test_start_handler_returning_user(self, mock_database, fsm_context):
        """Тест обработчика /start для существующего пользователя"""
        with patch('handlers.start.db', mock_database):
            from handlers.start import start_handler

            message = AsyncMock(spec=types.Message)
            message.from_user.id = 123

            mock_database.get_user_business.return_value = "Existing business info"

            await start_handler(message, fsm_context)

            # Проверяем, что отправлено сообщение для возвращающегося пользователя
            message.answer.assert_called_once()

    @pytest.mark.asyncio
    async def test_process_user_name(self, fsm_context):
        """Тест обработки имени пользователя"""
        with patch('handlers.start.db') as mock_db:
            from handlers.start import process_user_name

            message = AsyncMock(spec=types.Message)
            message.text = "Test User"

            # Устанавливаем начальное состояние
            await fsm_context.set_state(UserStates.waiting_user_name)

            await process_user_name(message, fsm_context)

            # Проверяем, что состояние обновлено
            state = await fsm_context.get_state()
            assert state == UserStates.waiting_business_description

            # Проверяем, что данные сохранены в состоянии
            data = await fsm_context.get_data()
            assert data['user_name'] == "Test User"

    @pytest.mark.asyncio
    async def test_financial_analysis_start(self, fsm_context):
        """Тест начала финансового анализа"""
        with patch('handlers.finance.db'):
            from handlers.finance import financial_analysis_start

            message = AsyncMock(spec=types.Message)

            await financial_analysis_start(message, fsm_context)

            # Проверяем, что состояние установлено
            state = await fsm_context.get_state()
            assert state == UserStates.waiting_financial_period

            message.answer.assert_called_once()

    @pytest.mark.asyncio
    async def test_process_financial_period_valid(self, fsm_context):
        """Тест обработки валидного периода"""
        with patch('handlers.finance.db'):
            from handlers.finance import process_financial_period

            message = AsyncMock(spec=types.Message)
            message.text = "месяц"

            # Устанавливаем начальное состояние
            await fsm_context.set_state(UserStates.waiting_financial_period)

            await process_financial_period(message, fsm_context)

            # Проверяем, что состояние обновлено
            state = await fsm_context.get_state()
            assert state == UserStates.waiting_financial_revenue

            # Проверяем, что данные сохранены
            data = await fsm_context.get_data()
            assert data['period'] == "месяц"

    @pytest.mark.asyncio
    async def test_process_financial_period_invalid(self, fsm_context):
        """Тест обработки невалидного периода"""
        with patch('handlers.finance.db'):
            from handlers.finance import process_financial_period

            message = AsyncMock(spec=types.Message)
            message.text = "invalid_period"

            # Устанавливаем начальное состояние
            await fsm_context.set_state(UserStates.waiting_financial_period)

            await process_financial_period(message, fsm_context)

            # Проверяем, что состояние не изменилось
            state = await fsm_context.get_state()
            assert state == UserStates.waiting_financial_period

            # Проверяем, что отправлено сообщение об ошибке
            message.answer.assert_called_once()

    @pytest.mark.asyncio
    async def test_legal_advice_start(self, fsm_context):
        """Тест начала юридической консультации"""
        with patch('handlers.legal.db'):
            from handlers.legal import legal_advice_start

            message = AsyncMock(spec=types.Message)

            await legal_advice_start(message, fsm_context)

            # Проверяем, что состояние установлено
            state = await fsm_context.get_state()
            assert state == UserStates.waiting_legal_category

            message.answer.assert_called_once()

    @pytest.mark.asyncio
    async def test_process_legal_category_valid(self, fsm_context):
        """Тест обработки валидной юридической категории"""
        with patch('handlers.legal.db'):
            from handlers.legal import process_legal_category

            message = AsyncMock(spec=types.Message)
            message.text = "Налоги и отчетность"

            # Устанавливаем начальное состояние
            await fsm_context.set_state(UserStates.waiting_legal_category)

            await process_legal_category(message, fsm_context)

            # Проверяем, что состояние обновлено
            state = await fsm_context.get_state()
            assert state == UserStates.waiting_legal_question_detailed

            # Проверяем, что данные сохранены
            data = await fsm_context.get_data()
            assert data['legal_category'] == "Налоги и отчетность"

