# tests/test_database.py
import pytest
import sqlite3
import os
import tempfile
from unittest.mock import patch, MagicMock
from database import Database


class TestDatabase:
    @pytest.fixture
    def temp_db(self):
        """Фикстура для временной базы данных"""
        with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as f:
            db_path = f.name
        db = Database(db_path)
        yield db
        # Очистка после тестов
        if os.path.exists(db_path):
            os.unlink(db_path)

    def test_init_db(self, temp_db):
        """Тест инициализации базы данных"""
        # Проверяем, что таблицы созданы
        conn = temp_db.get_connection()
        cursor = conn.cursor()

        # Проверяем таблицу users
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
        assert cursor.fetchone() is not None

        # Проверяем таблицу conversations
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='conversations'")
        assert cursor.fetchone() is not None

        conn.close()

    def test_save_and_get_user_business(self, temp_db):
        """Тест сохранения и получения информации о бизнесе"""
        user_id = 123
        username = "test_user"
        business_info = "Test business description"

        # Сохраняем информацию
        result = temp_db.save_user_business(user_id, username, business_info)
        assert result is True

        # Получаем информацию
        saved_info = temp_db.get_user_business(user_id)
        assert saved_info == business_info

    def test_save_conversation(self, temp_db):
        """Тест сохранения диалога"""
        user_id = 123
        message = "Test message"
        response = "Test response"

        result = temp_db.save_conversation(user_id, message, response)
        assert result is True

        # Проверяем, что диалог сохранен
        conversations = temp_db.get_user_conversations(user_id)
        assert len(conversations) == 1
        assert conversations[0][0] == message
        assert conversations[0][1] == response

    def test_get_user_business_not_found(self, temp_db):
        """Тест получения информации о несуществующем пользователе"""
        result = temp_db.get_user_business(999)
        assert result is None

    def test_database_error_handling(self):
        """Тест обработки ошибок базы данных"""
        # Создаем временную базу данных
        with tempfile.NamedTemporaryFile(delete=False, suffix='.db') as f:
            db_path = f.name

        try:
            db = Database(db_path)

            # Теперь патчим для эмуляции ошибки при запросе
            with patch.object(db, 'get_connection') as mock_connect:
                # Эмулируем ошибку базы данных
                mock_conn = MagicMock()
                mock_connect.return_value = mock_conn
                mock_conn.cursor.side_effect = sqlite3.Error("Database error")

                # Должен вернуть None при ошибке
                result = db.get_user_business(123)
                assert result is None
        finally:
            # Очистка
            if os.path.exists(db_path):
                os.unlink(db_path)

