# database.py
import sqlite3
from datetime import datetime
import logging
from typing import Optional, Tuple, Any

logger = logging.getLogger(__name__)


class Database:
    def __init__(self, db_path='business_bot.db'):
        self.db_path = db_path
        self.init_db()

    def get_connection(self):
        """Получить соединение с базой данных"""
        return sqlite3.connect(self.db_path)

    def init_db(self):
        """Инициализация базы данных с оптимизацией"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()

            # Включаем оптимизации SQLite
            cursor.execute("PRAGMA journal_mode=WAL")
            cursor.execute("PRAGMA synchronous=NORMAL")
            cursor.execute("PRAGMA cache_size=10000")
            cursor.execute("PRAGMA temp_store=MEMORY")

            # Таблица пользователей
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    business_info TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Таблица диалогов
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS conversations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    message TEXT,
                    response TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Индексы для ускорения запросов
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_conversations_user_id ON conversations(user_id)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_conversations_timestamp ON conversations(timestamp)')

            conn.commit()
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Database initialization error: {e}")
            raise
        finally:
            if conn:
                conn.close()

    def get_user_business(self, user_id: int) -> Optional[str]:
        """Получить информацию о бизнесе пользователя"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT business_info FROM users WHERE user_id = ?", (user_id,))
            result = cursor.fetchone()
            return result[0] if result else None
        except Exception as e:
            logger.error(f"Error getting user business: {e}")
            return None
        finally:
            if conn:
                conn.close()

    def save_user_business(self, user_id: int, username: str, business_info: str) -> bool:
        """Сохранить информацию о бизнесе пользователя"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO users (user_id, username, business_info) VALUES (?, ?, ?)",
                (user_id, username, business_info)
            )
            conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error saving user business: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def save_conversation(self, user_id: int, message: str, response: str) -> bool:
        """Сохранить диалог"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO conversations (user_id, message, response) VALUES (?, ?, ?)",
                (user_id, message, response)
            )
            conn.commit()
            return True
        except Exception as e:
            logger.error(f"Error saving conversation: {e}")
            return False
        finally:
            if conn:
                conn.close()

    def get_user_conversations(self, user_id: int, limit: int = 10) -> list:
        """Получить историю диалогов пользователя (для тестов)"""
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute(
                "SELECT message, response, timestamp FROM conversations WHERE user_id = ? ORDER BY timestamp DESC LIMIT ?",
                (user_id, limit)
            )
            return cursor.fetchall()
        except Exception as e:
            logger.error(f"Error getting user conversations: {e}")
            return []
        finally:
            if conn:
                conn.close()


# Глобальный экземпляр базы данных
db = Database()

