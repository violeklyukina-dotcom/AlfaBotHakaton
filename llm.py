# llm.py
import aiohttp
import os
import hashlib
import time
import asyncio
from typing import Dict, Optional
from dotenv import load_dotenv
import logging

from config.messages import msg_manager

load_dotenv()

logger = logging.getLogger(__name__)


class LLMClient:
    def __init__(self):
        self.base_url = os.getenv('OLLAMA_URL', 'http://localhost:11434')
        self.model = os.getenv('MODEL_NAME', 'llama3:8b-instruct-q4_K_M')
        self.cache: Dict[str, tuple] = {}
        self.cache_ttl = 3600  # 1 час
        self.lock = asyncio.Lock()
        self.session: Optional[aiohttp.ClientSession] = None
        logger.info(f"LLMClient initialized with model: {self.model}")

    async def get_session(self) -> aiohttp.ClientSession:
        """Получить или создать сессию"""
        if self.session is None or self.session.closed:
            timeout = aiohttp.ClientTimeout(total=300)  # 5 минут таймаут
            self.session = aiohttp.ClientSession(timeout=timeout)
        return self.session

    def _get_cache_key(self, prompt: str, context: str = None) -> str:
        """Генерация ключа для кэша"""
        content = f"{prompt}:{context}"
        return hashlib.md5(content.encode()).hexdigest()

    def _build_prompt_with_business_context(self, prompt: str, business_info: str = None) -> str:
        """Создание промпта с учетом информации о бизнесе пользователя"""
        base_prompt = msg_manager.get_system_prompt('base_assistant')

        # Добавляем информацию о бизнесе пользователя, если она есть
        if business_info:
            base_prompt += f"\n\nИнформация о бизнесе пользователя:\n{business_info}"

        # Ограничиваем длину промпта
        if len(prompt) > 500:
            prompt = prompt[:500] + "..."

        base_prompt += f"\n\nВопрос: {prompt}\n\nОтвет:"
        return base_prompt

    async def ask_llm(self, prompt: str, context: str = None, max_tokens: int = 800) -> str:
        """Оптимизированный запрос к LLM с кэшированием"""
        cache_key = self._get_cache_key(prompt, context)

        # Проверяем кэш
        async with self.lock:
            if cache_key in self.cache:
                response, timestamp = self.cache[cache_key]
                if time.time() - timestamp < self.cache_ttl:
                    logger.info("Cache hit")
                    return response
                else:
                    del self.cache[cache_key]

        # Если нет в кэше, делаем запрос
        try:
            # Используем бизнес-информацию как контекст
            full_prompt = self._build_prompt_with_business_context(prompt, business_info=context)
            session = await self.get_session()

            async with session.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": full_prompt,
                        "stream": False,
                        "options": {
                            "temperature": 0.3,
                            "top_p": 0.8,
                            "top_k": 20,
                            "num_predict": max_tokens,
                            "repeat_penalty": 1.1,
                            "num_thread": 4,
                        }
                    }
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    response_text = result.get('response', 'Не удалось получить ответ').strip()

                    # Сохраняем в кэш
                    async with self.lock:
                        self.cache[cache_key] = (response_text, time.time())

                    logger.info("LLM response generated successfully")
                    return response_text
                else:
                    error_text = await response.text()
                    error_msg = f"Ошибка API: {response.status} - {error_text}"
                    logger.error(error_msg)
                    return error_msg

        except Exception as e:
            error_msg = f"Ошибка соединения с Ollama: {str(e)}"
            logger.error(f"LLM connection error: {e}")
            return error_msg

    async def ask_llm_fast(self, prompt: str, context: str = None) -> str:
        """Сверхбыстрый запрос для простых ответов"""
        return await self.ask_llm(prompt, context, max_tokens=400)

    # В классе LLMClient в llm.py
    async def generate_detailed_financial_analysis(self, financial_data: dict, context: str = None) -> str:
        """Детальный анализ финансовых данных"""
        # Убедимся, что все необходимые ключи присутствуют
        required_keys = ['period', 'revenue', 'direct_costs', 'operational_costs',
                         'cash_balance', 'one_time_operations', 'debt_info']

        # Заполняем отсутствующие ключи значениями по умолчанию
        for key in required_keys:
            if key not in financial_data:
                financial_data[key] = 'не указано'

        prompt = msg_manager.get_llm_prompt(
            'financial_analysis',
            'user_prompt_template',
            **financial_data,
            business_info=context or ''
        )
        return await self.ask_llm(prompt, context, max_tokens=1000)

    async def ask_legal_question(self, question: str, category: str, context: str = None) -> str:
        """Юридическая консультация по категориям"""
        system_prompt = msg_manager.get_system_prompt(f'legal_{category.lower().replace(" ", "_")}')
        if not system_prompt:
            system_prompt = msg_manager.get_system_prompt('legal_general')

        prompt = msg_manager.get_llm_prompt(
            'legal_assistance',
            category.lower().replace(" ", "_"),
            question=question,
            business_info=context or ''
        )

        full_prompt = f"{system_prompt}\n\n{prompt}"
        return await self.ask_llm(full_prompt, context, max_tokens=1000)

    async def generate_service_agreement(self, context: str = None) -> str:
        """Генерация договора оказания услуг"""
        prompt = msg_manager.get_llm_prompt('service_agreement', 'user_prompt_template', business_info=context or '')
        return await self.ask_llm(prompt, context, max_tokens=1200)

    async def generate_business_ideas(self, context: str = None) -> str:
        """Генерация идей для бизнеса"""
        prompt = msg_manager.get_llm_prompt('business_ideas', 'user_prompt_template', business_info=context or '')
        return await self.ask_llm(prompt, context, max_tokens=1200)

    async def generate_social_post_detailed(self, post_data: dict, context: str = None) -> str:
        """Генерация поста для соцсетей на основе детальных данных"""
        prompt = msg_manager.get_llm_prompt(
            'social_media',
            'user_prompt_template',
            **post_data,
            business_info=context or ''
        )
        return await self.ask_llm(prompt, context, max_tokens=800)

    async def close(self):
        """Закрыть сессию"""
        if self.session and not self.session.closed:
            await self.session.close()
            self.session = None


# Глобальный экземпляр LLM клиента
llm = LLMClient()

