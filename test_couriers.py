import uuid
import requests
import pytest
import allure
from helpers import BASE_URL


def _u8() -> str:
    return uuid.uuid4().hex[:8]



# Фикстура: создает уникального курьера (для теста дубликата)

@pytest.fixture
def new_courier():
    login = f"login_{_u8()}"
    password = f"pass_{_u8()}"
    first_name = f"name_{_u8()}"
    payload = {"login": login, "password": password, "firstName": first_name}

    resp = requests.post(f"{BASE_URL}/courier", data=payload)  # API принимает form-data
    assert resp.status_code in (200, 201), f"Не удалось создать курьера в фикстуре: {resp.status_code} {resp.text}"


    # Явно убеждаемся, что контракт — JSON
    js = resp.json()
    if isinstance(js, dict) and "ok" in js:
        assert js["ok"] is True, f"Ожидали ok=true при создании в фикстуре, получили: {js}"

    return login, password, first_name



# Позитивный кейс: курьера можно создать

@allure.epic("Курьеры")
@allure.feature("Создание курьера")
@allure.story("Успешное создание курьера")
@allure.title("Курьера можно создать (201/200 + ok)")
def test_create_courier_success():
    payload = {
        "login": f"ok_login_{_u8()}",
        "password": f"ok_pass_{_u8()}",
        "firstName": f"ok_name_{_u8()}",
    }
    with allure.step("POST /courier — создаём нового курьера"):
        resp = requests.post(f"{BASE_URL}/courier", data=payload)
        allure.attach(resp.text, "create_response", allure.attachment_type.JSON)

    assert resp.status_code in (200, 201), f"Ожидали 200/201, получили {resp.status_code}: {resp.text}"

    # Если контракт подразумевает JSON — парсим без try/except
    js = resp.json()
    if isinstance(js, dict) and "ok" in js:
        assert js["ok"] is True, f"Ожидали ok=true, получили: {js}"



# Нельзя создать двух одинаковых курьеров

@allure.epic("Курьеры")
@allure.feature("Создание курьера")
@allure.story("Попытка создать курьера с уже существующим логином")
@allure.title("Повторное создание с тем же логином → 409")
def test_create_duplicate_courier(new_courier):
    login, password, first_name = new_courier
    payload = {"login": login, "password": password, "firstName": first_name}

    with allure.step("POST /courier — пробуем создать дубликат"):
        resp = requests.post(f"{BASE_URL}/courier", data=payload)
        allure.attach(resp.text, "duplicate_response", allure.attachment_type.JSON)

    assert resp.status_code == 409, f"Ожидали 409, получили {resp.status_code}: {resp.text}"

    js = resp.json()
    assert isinstance(js, dict), f"Ожидали JSON-ответ при 409, получили: {resp.text}"
    msg = js.get("message", "")
    assert "уже используется" in msg.lower(), f"Ожидали сообщение о дубликате, получили: {msg}"


# Чтобы создать курьера, нужно передать все обязательные поля
# login и password — обязательные; firstName — НЕ обязательное

@allure.epic("Курьеры")
@allure.feature("Создание курьера")
@allure.title("Отсутствуют обязательные поля → 400; без firstName — успех")
@pytest.mark.parametrize("missing_field", ["login", "password", "firstName"])
def test_create_courier_missing_required_field(missing_field):
    # уникальные значения, чтобы не словить 409 по логину
    payload = {
        "login": f"login_{_u8()}",
        "password": f"pass_{_u8()}",
        "firstName": f"name_{_u8()}",
    }
    payload.pop(missing_field)

    with allure.step(f"POST /courier — без поля: {missing_field}"):
        resp = requests.post(f"{BASE_URL}/courier", data=payload)
        allure.attach(resp.text, f"missing_{missing_field}_response", allure.attachment_type.JSON)

    if missing_field in ("login", "password"):
        assert resp.status_code == 400, (
            f"Ожидали 400 при отсутствии {missing_field}, получили {resp.status_code}: {resp.text}"
        )
        js = resp.json()
        # в контракте обычно возвращают {"message": "...Недостаточно данных..."}
        msg = (js.get("message") or "").lower()
        assert "недостаточно данных" in msg, f"Ожидали сообщение про недостаток данных, получили: {js}"
    else:
        # firstName — необязателен → ожидаем успешное создание
        assert resp.status_code in (200, 201), (
            f"Ожидали 200/201 при отсутствии firstName, получили {resp.status_code}: {resp.text}"
        )
        js = resp.json()
        if isinstance(js, dict) and "ok" in js:
            assert js["ok"] is True, f"Ожидали ok=true, получили: {js}"
