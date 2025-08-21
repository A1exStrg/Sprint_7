import requests
import pytest
import allure
from helpers import BASE_URL


@allure.epic("Заказы")
@allure.feature("Создание заказа")
@pytest.mark.parametrize("color", [
    ["BLACK"],
    ["GREY"],
    ["BLACK", "GREY"],
    []
])
def test_create_order_with_different_colors(color):
    payload = {
        "firstName": "Test",
        "lastName": "User",
        "address": "Test Street",
        "metroStation": 4,
        "phone": "+79999999999",
        "rentTime": 5,
        "deliveryDate": "2025-08-15",
        "comment": "Test comment",
        "color": color
    }
    with allure.step(f"Создание заказа с цветом: {color}"):
        response = requests.post(f'{BASE_URL}/orders', json=payload)

    with allure.step("Проверяем статус код и наличие track в ответе"):
        assert response.status_code == 201
        assert "track" in response.json()


@allure.epic("Заказы")
@allure.feature("Получение списка заказов")
def test_get_orders_list():
    with allure.step("Отправляем запрос на получение списка заказов"):
        response = requests.get(f"{BASE_URL}/orders")

    with allure.step("Проверяем, что статус код = 200"):
        assert response.status_code == 200

    with allure.step("Проверяем, что в ответе есть ключ 'orders' и это список"):
        body = response.json()
        assert "orders" in body
        assert isinstance(body["orders"], list)
