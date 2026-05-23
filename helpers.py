import random
import string
import requests

BASE_URL = "https://stellarburgers.education-services.ru/api"
INVALID_INGREDIENT = "invalidhash000000000000"

def get_valid_ingredient():
    """Получает реальный id первого ингредиента из базы сервера."""
    response = requests.get(f"{BASE_URL}/ingredients")
    return response.json()["data"][0]["_id"]

def random_string(length=8):
    """Генерирует случайную строку из строчных букв."""
    return "".join(random.choices(string.ascii_lowercase, k=length))

def generate_user():
    """Генерирует данные уникального пользователя."""
    return {
        "email": f"{random_string()}@test.com",
        "password": random_string(),
        "name": random_string(),
    }

def get_token(user):
    """Регистрирует пользователя и возвращает accessToken."""
    response = requests.post(f"{BASE_URL}/auth/register", json=user)
    return response.json()["accessToken"]

def auth_headers(token):
    """Возвращает заголовок авторизации."""
    return {"Authorization": token}
