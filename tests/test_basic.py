import pytest
import sys
import os

# Добавляем корневую директорию в путь для импортов
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def test_imports():
    """Тест базовых импортов"""
    try:
        from database import Database
        from llm import LLMClient
        from states import UserStates
        from keyboards import main_keyboard
        from config.messages import msg_manager
        assert True
    except ImportError as e:
        pytest.fail(f"Import error: {e}")


def test_message_manager():
    """Тест менеджера сообщений"""
    from config.messages import msg_manager

    # Проверяем, что сообщения загружены
    assert msg_manager.messages is not None
    assert 'bot_messages' in msg_manager.messages
    assert 'llm_prompts' in msg_manager.messages


def test_states():
    """Тест состояний"""
    from states import UserStates

    # Проверяем, что состояния определены
    assert hasattr(UserStates, 'waiting_user_name')
    assert hasattr(UserStates, 'waiting_financial_period')
    assert hasattr(UserStates, 'waiting_legal_category')

