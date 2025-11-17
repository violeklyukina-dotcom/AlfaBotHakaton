import asyncio
import os
from dotenv import load_dotenv
from llm import llm

load_dotenv()


async def test_social_generation():
    """Тестируем генерацию постов"""

    test_data = {
        'platform': 'Телеграм',
        'goal': 'Продажа товара/услуги',
        'cta': 'Закажите сейчас / Узнайте цену',
        'message': 'Запускаем новую коллекцию осеннего кофе с уникальными вкусами',
        'tone': 'Дружеский и неформальный',
        'details': 'Акция действует до конца недели, скидка 15% на первую покупку'
    }

    business_info = "Кофейня в центре города, целевая аудитория - молодежь 20-35 лет"

    print("🧪 Тестируем генерацию поста...")
    print(f"Данные: {test_data}")

    try:
        response = await llm.generate_social_post_detailed(test_data, business_info)
        print(f"✅ Успех! Сгенерированный пост:\n{response}")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        await llm.close()


if __name__ == "__main__":
    asyncio.run(test_social_generation())

