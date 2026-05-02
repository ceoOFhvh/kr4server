import pytest
from faker import Faker

faker = Faker()

# --- Тесты для Задания 10.2 (Валидация) ---

@pytest.mark.asyncio
async def test_register_user_valid(client):
    """Успешная регистрация с валидными данными"""
    payload = {
        "username": faker.user_name(),
        "age": 25,
        "email": faker.email(),
        "password": "strongpass123",
        "phone": "+1234567890"
    }
    response = await client.post("/users/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == payload["username"]
    assert data["email"] == payload["email"]

@pytest.mark.asyncio
async def test_register_user_invalid_age(client):
    """Ошибка валидации: возраст <= 18"""
    payload = {
        "username": faker.user_name(),
        "age": 17, # Должно быть > 18
        "email": faker.email(),
        "password": "strongpass123"
    }
    response = await client.post("/users/register", json=payload)
    assert response.status_code == 422
    json_resp = response.json()
    assert json_resp["error_code"] == 422

@pytest.mark.asyncio
async def test_register_user_invalid_email(client):
    """Ошибка валидации: неверный email"""
    payload = {
        "username": faker.user_name(),
        "age": 20,
        "email": "not-an-email",
        "password": "strongpass123"
    }
    response = await client.post("/users/register", json=payload)
    assert response.status_code == 422

# --- Тесты для Задания 11.2 (CRUD Users) ---

@pytest.mark.asyncio
async def test_create_user_crud(client):
    """Создание пользователя через CRUD эндпоинт"""
    payload = {
        "username": faker.user_name(),
        "age": 30,
        "email": faker.email(),
        "password": "password12345678"
    }
    response = await client.post("/users", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["username"] == payload["username"]

@pytest.mark.asyncio
async def test_get_existing_user(client):
    """Получение существующего пользователя"""
    # Сначала создадим
    payload = {
        "username": faker.user_name(),
        "age": 25,
        "email": faker.email(),
        "password": "password12345678"
    }
    create_resp = await client.post("/users", json=payload)
    user_id = create_resp.json()["id"]

    # Теперь получим
    response = await client.get(f"/users/{user_id}")
    assert response.status_code == 200
    assert response.json()["username"] == payload["username"]

@pytest.mark.asyncio
async def test_get_non_existing_user(client):
    """Получение несуществующего пользователя (404)"""
    response = await client.get("/users/99999")
    assert response.status_code == 404

@pytest.mark.asyncio
async def test_delete_user(client):
    """Удаление существующего пользователя"""
    # Создаем
    payload = {
        "username": faker.user_name(),
        "age": 25,
        "email": faker.email(),
        "password": "password12345678"
    }
    create_resp = await client.post("/users", json=payload)
    user_id = create_resp.json()["id"]

    # Удаляем
    response = await client.delete(f"/users/{user_id}")
    assert response.status_code == 204

    # Проверяем, что удален
    get_resp = await client.get(f"/users/{user_id}")
    assert get_resp.status_code == 404

@pytest.mark.asyncio
async def test_delete_non_existing_user(client):
    """Повторное удаление или удаление несуществующего (404)"""
    response = await client.delete("/users/99999")
    assert response.status_code == 404

# --- Тесты для Задания 10.1 (Кастомные исключения) ---

@pytest.mark.asyncio
async def test_custom_exception_a(client):
    response = await client.get("/trigger-a")
    assert response.status_code == 400
    data = response.json()
    assert data["error_code"] == 400
    assert "Error Type A" in data["message"]

@pytest.mark.asyncio
async def test_custom_exception_b(client):
    response = await client.get("/trigger-b/5")
    assert response.status_code == 404
    data = response.json()
    assert data["error_code"] == 404