import requests
import pytest
import allure
from helpers import BASE_URL


@allure.epic("Курьеры")
@allure.feature("Авторизация")
def test_login_success(new_courier):
    login, password, _ = new_courier
    payload = {"login": login, "password": password}
    with allure.step("Отправка запроса на авторизацию"):
        response = requests.post(f'{BASE_URL}/courier/login', data=payload)
    assert response.status_code == 200
    assert "id" in response.json()


@allure.epic("Курьеры")
@allure.feature("Авторизация")
def test_login_wrong_password(new_courier):
    login, _, _ = new_courier
    payload = {"login": login, "password": "wrongpass"}
    with allure.step("Отправка запроса с неверным паролем"):
        response = requests.post(f'{BASE_URL}/courier/login', data=payload)
    assert response.status_code == 404
    assert "Учетная запись не найдена" in response.text


@allure.epic("Курьеры")
@allure.feature("Авторизация")
@pytest.mark.parametrize("missing_field", ["login", "password"])
def test_login_missing_field(new_courier, missing_field):
    login, password, _ = new_courier
    payload = {"login": login, "password": password}
    payload.pop(missing_field)
    with allure.step(f"Отправка запроса без поля {missing_field}"):
        response = requests.post(f'{BASE_URL}/courier/login', data=payload)
    assert response.status_code == 400
    assert "Недостаточно данных" in response.text


@allure.epic("Курьеры")
@allure.feature("Авторизация")
def test_login_nonexistent_user():
    payload = {"login": "fake_user_12345", "password": "fake_pass"}
    with allure.step("Попытка авторизации несуществующего пользователя"):
        response = requests.post(f'{BASE_URL}/courier/login', json=payload)
    assert response.status_code == 404, f"Ожидали 404, получили {response.status_code}: {response.text}"
    assert "Учетная запись не найдена" in response.text
