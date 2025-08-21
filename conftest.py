import pytest
import allure
from helpers import register_new_courier_and_return_login_password, BASE_URL
import requests


@pytest.fixture
@allure.step("Создание нового курьера для теста")
def new_courier():
    login, password, first_name = register_new_courier_and_return_login_password()
    yield login, password, first_name
    # Очистка после теста
    with allure.step("Удаление тестового курьера"):
        login_payload = {"login": login, "password": password}
        login_response = requests.post(f"{BASE_URL}/courier/login", data=login_payload)
        if login_response.status_code == 200:
            courier_id = login_response.json().get("id")
            requests.delete(f"{BASE_URL}/courier/{courier_id}")
