import allure
import pytest
import requests
from helpers import BASE_URL, generate_user, auth_headers

@allure.feature("Создание пользователя")
class TestCreateUser:

    @allure.title("Создание уникального пользователя")
    def test_create_unique_user_returns_success(self, new_registered_user):
        with allure.step("Проверить код ответа 200 и success: true"):
            assert new_registered_user.status_code == 200
            assert new_registered_user.json()["success"] is True

    @allure.title("Создание уже зарегистрированного пользователя")
    def test_create_existing_user_returns_403(self, registered_user):
        user = registered_user["user"]
        with allure.step("Повторно отправить POST /auth/register с теми же данными"):
            response = requests.post(f"{BASE_URL}/auth/register", json=user)

        with allure.step("Проверить код ответа 403 и сообщение об ошибке"):
            assert response.status_code == 403
            assert response.json()["message"] == "User already exists"

    @allure.title("Создание пользователя без обязательного поля: {missing_field}")
    @pytest.mark.parametrize("missing_field", ["email", "password", "name"])
    def test_create_user_without_required_field_returns_403(self, missing_field):
        user = generate_user()
        del user[missing_field]
        with allure.step(f"Отправить POST /auth/register без поля '{missing_field}'"):
            response = requests.post(f"{BASE_URL}/auth/register", json=user)

        with allure.step("Проверить код ответа 403 и сообщение об ошибке"):
            assert response.status_code == 403
            assert (
                response.json()["message"]
                == "Email, password and name are required fields"
            )

@allure.feature("Логин пользователя")
class TestLoginUser:

    @allure.title("Логин под существующим пользователем")
    def test_login_existing_user_returns_success(self, registered_user):
        user = registered_user["user"]
        with allure.step("Отправить POST /auth/login с верными данными"):
            response = requests.post(
                f"{BASE_URL}/auth/login",
                json={"email": user["email"], "password": user["password"]},
            )

        with allure.step("Проверить код ответа 200 и success: true"):
            assert response.status_code == 200
            assert response.json()["success"] is True

    @allure.title("Логин с неверными учётными данными")
    def test_login_with_wrong_credentials_returns_401(self):
        with allure.step("Отправить POST /auth/login с неверными email и паролем"):
            response = requests.post(
                f"{BASE_URL}/auth/login",
                json={"email": "wrong@test.com", "password": "wrongpass"},
            )

        with allure.step("Проверить код ответа 401 и сообщение об ошибке"):
            assert response.status_code == 401
            assert response.json()["message"] == "email or password are incorrect"


@allure.feature("Изменение данных пользователя")
class TestUpdateUser:

    @allure.title("Изменение поля '{field}' с авторизацией")
    @pytest.mark.parametrize(
        "field, new_value",
        [
            ("name", "updated_name"),
            ("email", None),
        ],
    )
    def test_update_user_with_auth_returns_success(
        self, registered_user, field, new_value
    ):
        token = registered_user["token"]
        value = new_value or f"upd_{registered_user['user']['email']}"
        with allure.step(f"Отправить PATCH /auth/user с токеном, поле '{field}'"):
            response = requests.patch(
                f"{BASE_URL}/auth/user",
                json={field: value},
                headers=auth_headers(token),
            )

        with allure.step("Проверить код ответа 200 и success: true"):
            assert response.status_code == 200
            assert response.json()["success"] is True

    @allure.title("Изменение поля '{field}' без авторизации")
    @pytest.mark.parametrize(
        "field, new_value",
        [
            ("name", "updated_name"),
            ("email", "updated@test.com"),
        ],
    )
    def test_update_user_without_auth_returns_401(self, field, new_value):
        with allure.step(f"Отправить PATCH /auth/user без токена, поле '{field}'"):
            response = requests.patch(f"{BASE_URL}/auth/user", json={field: new_value})

        with allure.step("Проверить код ответа 401 и сообщение об ошибке"):
            assert response.status_code == 401
            assert response.json()["message"] == "You should be authorised"
