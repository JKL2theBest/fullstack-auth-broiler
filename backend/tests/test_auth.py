import pytest
from httpx import AsyncClient


class TestAuth:
    """Набор тестов для эндпоинтов аутентификации (/api/v1/auth)."""

    @pytest.mark.asyncio
    async def test_successful_registration(self):
        """Тест: Успешная регистрация нового пользователя."""
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/register",
                json={"login": "testuser123", "password": "TestPass123!"},
            )

        assert response.status_code == 201
        data = response.json()
        # ВАЖНО: Этот ассерт неверен. API возвращает объект UserPublic.
        # assert data["message"] == "user создан"
        assert "login" in data
        assert data["login"] == "testuser123"

    @pytest.mark.asyncio
    async def test_duplicate_login_registration(self):
        """Тест: Попытка регистрации с уже существующим логином."""
        # Шаг 1: Создаем пользователя.
        async with AsyncClient(base_url="http://test") as ac:
            await ac.post(
                "/api/v1/auth/register",
                json={"login": "duplicatelogin", "password": "TestPass123!"},
            )

        # Шаг 2: Пытаемся создать пользователя с тем же логином.
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/register",
                json={
                    "login": "duplicatelogin",
                    "password": "AnotherPass123!",
                },
            )

        assert response.status_code == 409
        data = response.json()
        assert "already exists" in data["detail"]

    @pytest.mark.asyncio
    async def test_weak_password_registration(self):
        """Тест: Попытка регистрации со слабым паролем (не соответствует политике)."""
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/register",
                json={"login": "testuser", "password": "weakpass"},
            )

        assert response.status_code == 422
        data = response.json()
        # Проверяем, что в ответе есть ошибки валидации, относящиеся к полю password.
        password_errors = [
            detail for detail in data["detail"] if "password" in str(detail).lower()
        ]
        assert len(password_errors) > 0

    @pytest.mark.asyncio
    async def test_invalid_login_registration(self):
        """Тест: Попытка регистрации с некорректным логином (слишком короткий)."""
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/register",
                json={"login": "ab", "password": "TestPass123!"},
            )

        assert response.status_code == 422
        data = response.json()
        login_errors = [
            detail for detail in data["detail"] if "login" in str(detail).lower()
        ]
        assert len(login_errors) > 0

    @pytest.mark.asyncio
    async def test_successful_login(self):
        """Тест: Успешный вход существующего пользователя."""
        # Шаг 1: Регистрируем пользователя.
        async with AsyncClient(base_url="http://test") as ac:
            await ac.post(
                "/api/v1/auth/register",
                json={"login": "logintest", "password": "TestPass123!"},
            )

        # Шаг 2: Пытаемся войти с корректными данными.
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/login",
                json={"login": "logintest", "password": "TestPass123!"},
            )

        assert response.status_code == 200
        data = response.json()
        # ВАЖНО: Этот ассерт неверен. API возвращает TokenResponse.
        # assert data["message"] == "Authentication successful"
        assert "access_token" in data
        assert data["token_type"] == "bearer"

    @pytest.mark.asyncio
    async def test_invalid_login_credentials(self):
        """Тест: Попытка входа с несуществующим логином."""
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/login",
                json={"login": "nonexistent", "password": "wrongpass"},
            )

        assert response.status_code == 401
        data = response.json()
        assert "Invalid login or password" in data["detail"]

    @pytest.mark.asyncio
    async def test_login_wrong_password(self):
        """Тест: Попытка входа с существующим логином, но неверным паролем."""
        # Шаг 1: Регистрируем пользователя.
        async with AsyncClient(base_url="http://test") as ac:
            await ac.post(
                "/api/v1/auth/register",
                json={"login": "passwordtest", "password": "TestPass123!"},
            )

        # Шаг 2: Пытаемся войти с неверным паролем.
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/login",
                json={"login": "passwordtest", "password": "WrongPass123!"},
            )

        assert response.status_code == 401
        data = response.json()
        assert "Invalid login or password" in data["detail"]
