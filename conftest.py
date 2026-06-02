import pytest
import requests
from helpers import generate_user, get_token, auth_headers, get_valid_ingredient
from urls import REGISTER_URL, USER_URL

@pytest.fixture
def new_registered_user():
    """Регистрирует пользователя, возвращает ответ. После теста удаляет его."""
    user = generate_user()
    response = requests.post(REGISTER_URL, json=user)
    token = response.json()["accessToken"]
    yield response
    requests.delete(USER_URL, headers=auth_headers(token))

@pytest.fixture
def registered_user():
    """Регистрирует пользователя, возвращает данные и токен. После теста удаляет его."""
    user = generate_user()
    token = get_token(user)
    yield {"user": user, "token": token}
    requests.delete(USER_URL, headers=auth_headers(token))

@pytest.fixture
def valid_ingredient():
    """Возвращает id первого валидного ингредиента из базы сервера."""
    return get_valid_ingredient()
