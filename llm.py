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
        self.base_url = os.getenv('OLLAMA_URL', 'http://89.179.126.41:56555')
        self.model = os.getenv('MODEL_NAME', 'llama3:8b-instruct-q4_K_M')
        self.cache: Dict[str, tuple] = {}
        self.cache_ttl = 3600  # 1 час
        self.lock = asyncio.Lock()
        self.session: Optional[aiohttp.ClientSession] = None
        logger.info(f"LLMClient initialized with model: {self.model} at {self.base_url}")

    async def get_session(self) -> aiohttp.ClientSession:
        """Получить или создать сессию"""
        if self.session is None or self.session.closed:
            timeout = aiohttp.ClientTimeout(total=120)  # Увеличиваем таймаут до 2 минут
            connector = aiohttp.TCPConnector(limit=10, limit_per_host=5)  # Ограничиваем соединения
            self.session = aiohttp.ClientSession(timeout=timeout, connector=connector)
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

            # Используем более простой формат запроса для совместимости
            request_data = {
                "model": self.model,
                "prompt": full_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.3,
                    "top_p": 0.8,
                    "num_predict": max_tokens,
                }
            }

            logger.info(f"Sending request to {self.base_url}/api/generate")

            async with session.post(
                    f"{self.base_url}/api/generate",
                    json=request_data,
                    timeout=60  # Таймаут 60 секунд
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
                    return f"Извините, произошла ошибка при обращении к AI. Пожалуйста, попробуйте позже."

        except asyncio.TimeoutError:
            error_msg = "Таймаут при обращении к AI. Сервер не ответил вовремя."
            logger.error(error_msg)
            return "Извините, сервер AI перегружен. Пожалуйста, попробуйте через несколько минут."
        except Exception as e:
            error_msg = f"Ошибка соединения с AI: {str(e)}"
            logger.error(f"LLM connection error: {e}")
            return "Извините, временные проблемы с подключением к AI. Пожалуйста, попробуйте позже."

    async def ask_llm_fast(self, prompt: str, context: str = None) -> str:
        """Сверхбыстрый запрос для простых ответов"""
        return await self.ask_llm(prompt, context, max_tokens=400)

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
        try:
            # Извлекаем данные с правильными ключами
            platform = post_data.get('platform', 'соцсети')
            goal = post_data.get('goal', 'не указана')
            cta = post_data.get('cta', 'не указан')
            message = post_data.get('message', 'не указано')
            tone = post_data.get('tone', 'нейтральный')
            details = post_data.get('details', 'нет дополнительных деталей')

            # Создаем промпт вручную для надежности
            prompt = f"""
    Создай пост для социальных сетей со следующими параметрами:

    ПЛАТФОРМА: {platform}
    ЦЕЛЬ ПОСТА: {goal}
    ПРИЗЫВ К ДЕЙСТВИЮ: {cta}
    КЛЮЧЕВОЕ СООБЩЕНИЕ: {message}
    ТОН ОБЩЕНИЯ: {tone}
    ОСОБЫЕ ДЕТАЛИ: {details}

    ИНФОРМАЦИЯ О БИЗНЕСЕ:
    {context or 'не указана'}

    Создай готовый к публикации пост, адаптированный под указанную платформу и цели. 
    Пост должен быть engaging и соответствовать выбранному тону.
    Отвечай на русском языке.
    """

            logger.info(f"Отправляем промпт для генерации поста: {prompt[:200]}...")
            response = await self.ask_llm(prompt, context, max_tokens=800)
            return response

        except Exception as e:
            logger.error(f"Ошибка в generate_social_post_detailed: {e}")
            return f"Извините, произошла ошибка при генерации поста: {str(e)}"


# Глобальный экземпляр LLM клиента
llm = LLMClient()

