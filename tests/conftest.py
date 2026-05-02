import pytest
import pytest_asyncio
from httpx import AsyncClient, ASGITransport
from app.main import app, users_db # Убедитесь, что путь верный

@pytest.fixture(autouse=True)
def clean_db():
    """Очищает in-memory базу перед каждым тестом"""
    users_db.clear()
    yield

# ВАЖНО: Добавлен декоратор @pytest_asyncio.fixture
@pytest_asyncio.fixture
async def client():
    """Создает асинхронный клиент для тестов"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac