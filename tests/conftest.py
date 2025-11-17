import pytest
import asyncio
from unittest.mock import Mock, AsyncMock
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage

from database import Database
from llm import LLMClient


@pytest.fixture
def mock_database():
    """Фикстура для мока базы данных"""
    db = Mock(spec=Database)
    db.get_user_business.return_value = "Test Business Info"
    db.save_user_business.return_value = True
    db.save_conversation.return_value = True
    return db


@pytest.fixture
def mock_llm():
    """Фикстура для мока LLM клиента"""
    llm = Mock(spec=LLMClient)
    llm.ask_llm_fast = AsyncMock(return_value="Test response")
    llm.generate_detailed_financial_analysis = AsyncMock(return_value="Financial analysis")
    llm.ask_legal_question = AsyncMock(return_value="Legal advice")
    llm.generate_service_agreement = AsyncMock(return_value="Service agreement")
    llm.generate_business_ideas = AsyncMock(return_value="Business ideas")
    llm.generate_social_post_detailed = AsyncMock(return_value="Social media post")
    return llm


@pytest.fixture
def fsm_context():
    """Фикстура для FSM контекста"""
    storage = MemoryStorage()
    return FSMContext(storage=storage)


@pytest.fixture
def event_loop():
    """Фикстура для event loop"""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

