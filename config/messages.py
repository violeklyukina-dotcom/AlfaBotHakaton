# config/messages.py
import json
import os
from typing import Dict, Any


class MessageManager:
    def __init__(self, messages_file='config/messages.json'):
        self.messages_file = messages_file
        self.messages = self._load_messages()

    def _load_messages(self) -> Dict[str, Any]:
        """Загрузка сообщений из JSON файла"""
        try:
            with open(self.messages_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Warning: Messages file {self.messages_file} not found")
            return {}
        except json.JSONDecodeError as e:
            print(f"Error loading messages file: {e}")
            return {}

    def get_system_prompt(self, prompt_key: str) -> str:
        """Получить системный промпт"""
        return self.messages.get('system_prompts', {}).get(prompt_key, '')

    def get_bot_message(self, category: str, message_key: str, **kwargs) -> str:
        """Получить сообщение бота с подстановкой переменных"""
        message = self.messages.get('bot_messages', {}).get(category, {}).get(message_key, '')
        return message.format(**kwargs) if kwargs else message

    def get_llm_prompt(self, category: str, prompt_key: str, **kwargs) -> str:
        """Получить промпт для LLM с подстановкой переменных"""
        prompt_data = self.messages.get('llm_prompts', {}).get(category, {})
        prompt = prompt_data.get(prompt_key, '')
        return prompt.format(**kwargs) if kwargs else prompt


# Глобальный экземпляр менеджера сообщений
msg_manager = MessageManager()

