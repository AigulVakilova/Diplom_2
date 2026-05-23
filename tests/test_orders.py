import allure
import requests
from helpers import BASE_URL, INVALID_INGREDIENT, auth_headers

@allure.feature("Создание заказа")
class TestCreateOrder:

    @allure.title("Создание заказа с авторизацией")
    def test_create_order_with_auth(self, registered_user, valid_ingredient):
        token = registered_user["token"]
        with allure.step("Отправить POST /orders с токеном"):
            response = requests.post(
                f"{BASE_URL}/orders",
                json={"ingredients": [valid_ingredient]},
                headers=auth_headers(token),
            )

        with allure.step("Проверить код ответа 200 и success: true"):
            assert response.status_code == 200
            assert response.json()["success"] is True

    @allure.title("Создание заказа с ингредиентами")
    def test_create_order_with_ingredients(self, registered_user, valid_ingredient):
        token = registered_user["token"]
        with allure.step("Отправить POST /orders с валидным ингредиентом"):
            response = requests.post(
                f"{BASE_URL}/orders",
                json={"ingredients": [valid_ingredient]},
                headers=auth_headers(token),
            )

        with allure.step("Проверить наличие номера заказа в ответе"):
            assert response.status_code == 200
            assert response.json()["order"]["number"] > 0       

    @allure.title("Создание заказа без авторизации")
    def test_create_order_without_auth_returns_success(self, valid_ingredient):
        with allure.step("Отправить POST /orders без токена с валидным ингредиентом"):
            response = requests.post(
                f"{BASE_URL}/orders",
                json={"ingredients": [valid_ingredient]},
            )

        with allure.step("Проверить код ответа 200 и success: true"):
            assert response.status_code == 200
            assert response.json()["success"] is True

    @allure.title("Создание заказа без ингредиентов")
    def test_create_order_without_ingredients_returns_400(self, registered_user):
        token = registered_user["token"]
        with allure.step("Отправить POST /orders с пустым списком ингредиентов"):
            response = requests.post(
                f"{BASE_URL}/orders",
                json={"ingredients": []},
                headers=auth_headers(token),
            )

        with allure.step("Проверить код ответа 400 и сообщение об ошибке"):
            assert response.status_code == 400
            assert response.json()["message"] == "Ingredient ids must be provided"

    @allure.title("Создание заказа с невалидным хешем ингредиента")
    def test_create_order_with_invalid_ingredient_returns_500(self, registered_user):
        token = registered_user["token"]
        with allure.step("Отправить POST /orders с невалидным хешем ингредиента"):
            response = requests.post(
                f"{BASE_URL}/orders",
                json={"ingredients": [INVALID_INGREDIENT]},
                headers=auth_headers(token),
            )

        with allure.step("Проверить код ответа 500"):
            assert response.status_code == 500


@allure.feature("Получение заказов пользователя")
class TestGetOrders:

    @allure.title("Получение заказов авторизованного пользователя")
    def test_get_orders_with_auth_returns_success(self, registered_user, valid_ingredient):
        token = registered_user["token"]
        with allure.step("Создать заказ для наполнения истории"):
            requests.post(
                f"{BASE_URL}/orders",
                json={"ingredients": [valid_ingredient]},
                headers=auth_headers(token),
            )
                
        with allure.step("Отправить GET /orders с токеном"):
            response = requests.get(f"{BASE_URL}/orders", headers=auth_headers(token))

        with allure.step("Проверить код ответа 200, success: true и наличие списка заказов"):
            assert response.status_code == 200
            assert response.json()["success"] is True
            assert isinstance(response.json()["orders"], list)

    @allure.title("Получение заказов неавторизованного пользователя")
    def test_get_orders_without_auth_returns_401(self):
        with allure.step("Отправить GET /orders без токена"):
            response = requests.get(f"{BASE_URL}/orders")

        with allure.step("Проверить код ответа 401 и сообщение об ошибке"):
            assert response.status_code == 401
            assert response.json()["message"] == "You should be authorised"
