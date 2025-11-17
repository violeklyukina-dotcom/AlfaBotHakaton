# tests/test_llm.py
import pytest
import aiohttp
from unittest.mock import patch, AsyncMock
from llm import LLMClient


class TestLLMClient:
    @pytest.fixture
    def llm_client(self):
        """Фикстура для LLM клиента"""
        client = LLMClient()
        client.base_url = "http://test-ollama:11434"
        return client

    def test_build_prompt_with_business_context(self, llm_client):
        """Тест построения промпта с контекстом бизнеса"""
        prompt = "Test question"
        business_info = "Test business info"

        result = llm_client._build_prompt_with_business_context(prompt, business_info)

        assert prompt in result
        assert business_info in result

    @pytest.mark.asyncio
    async def test_ask_llm_success(self, llm_client):
        """Тест успешного запроса к LLM"""
        test_response = "Test response from LLM"

        with patch('aiohttp.ClientSession.post') as mock_post:
            mock_response = AsyncMock()
            mock_response.status = 200
            mock_response.json.return_value = {"response": test_response}
            mock_post.return_value.__aenter__.return_value = mock_response

            response = await llm_client.ask_llm("Test prompt")

            assert response == test_response

    @pytest.mark.asyncio
    async def test_ask_llm_api_error(self, llm_client):
        """Тест обработки ошибки API"""
        with patch('aiohttp.ClientSession.post') as mock_post:
            mock_response = AsyncMock()
            mock_response.status = 500
            mock_response.text.return_value = "Internal server error"
            mock_post.return_value.__aenter__.return_value = mock_response

            response = await llm_client.ask_llm("Test prompt")

            assert "Ошибка API: 500" in response

    @pytest.mark.asyncio
    async def test_ask_llm_connection_error(self, llm_client):
        """Тест обработки ошибки соединения"""
        with patch('aiohttp.ClientSession.post', side_effect=aiohttp.ClientError("Connection error")):
            response = await llm_client.ask_llm("Test prompt")

            assert "Ошибка соединения с Ollama" in response

    @pytest.mark.asyncio
    async def test_generate_financial_analysis(self, llm_client):
        """Тест генерации финансового анализа"""
        financial_data = {
            'period': 'месяц',
            'revenue': '100000',
            'direct_costs': '50000',
            'operational_costs': '20000',
            'cash_balance': '30000',  # Добавляем отсутствующие поля
            'one_time_operations': 'нет',
            'debt_info': 'нет задолженностей'
        }

        with patch.object(llm_client, 'ask_llm', AsyncMock(return_value="Financial analysis result")):
            result = await llm_client.generate_detailed_financial_analysis(financial_data)

            assert result == "Financial analysis result"
            llm_client.ask_llm.assert_called_once()

    @pytest.mark.asyncio
    async def test_ask_legal_question(self, llm_client):
        """Тест юридического вопроса"""
        with patch.object(llm_client, 'ask_llm', AsyncMock(return_value="Legal advice")):
            result = await llm_client.ask_legal_question("Test legal question", "Налоги и отчетность")

            assert result == "Legal advice"
            llm_client.ask_llm.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_service_agreement(self, llm_client):
        """Тест генерации договора"""
        with patch.object(llm_client, 'ask_llm', AsyncMock(return_value="Service agreement")):
            result = await llm_client.generate_service_agreement()

            assert result == "Service agreement"
            llm_client.ask_llm.assert_called_once()

    @pytest.mark.asyncio
    async def test_generate_business_ideas(self, llm_client):
        """Тест генерации бизнес-идей"""
        with patch.object(llm_client, 'ask_llm', AsyncMock(return_value="Business ideas")):
            result = await llm_client.generate_business_ideas()

            assert result == "Business ideas"
            llm_client.ask_llm.assert_called_once()

