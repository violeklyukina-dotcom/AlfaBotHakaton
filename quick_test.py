import asyncio
from llm import llm


async def test_llm():
    print("🧪 Тестируем подключение к LLaMA...")

    try:
        response = await llm.ask_llm("Привет! Ответь коротко - ты работаешь?")
        print(f"✅ Ответ получен: {response}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        await llm.close()


if __name__ == "__main__":
    asyncio.run(test_llm())

