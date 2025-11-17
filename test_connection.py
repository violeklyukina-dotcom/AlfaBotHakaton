import requests
import json


def test_connection():
    url = "http://89.179.126.41:56555/api/generate"

    test_data = {
        "model": "llama3:8b-instruct-q4_K_M",
        "prompt": "Привет! Ответь коротко - ты работаешь?",
        "stream": False
    }

    try:
        response = requests.post(url, json=test_data, timeout=30)
        print(f"Status Code: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            print("✅ Соединение успешно!")
            print(f"Ответ от модели: {result.get('response', 'No response')}")
        else:
            print(f"❌ Ошибка: {response.status_code}")
            print(f"Текст ответа: {response.text}")
    except Exception as e:
        print(f"❌ Ошибка соединения: {e}")


if __name__ == "__main__":
    test_connection()

