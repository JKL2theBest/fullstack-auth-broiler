import pytest
from httpx import AsyncClient
from app.main import app


class TestAuth:
    """Тесты аутентификации пользователей."""

    @pytest.mark.asyncio
    async def test_successful_registration(self):
        """Тест успешной регистрации пользователя."""
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/register",
                json={
                    "login": "testuser123",
                    "password": "TestPass123!"
                }
            )

        assert response.status_code == 201
        data = response.json()
        assert data["message"] == "user создан"

    @pytest.mark.asyncio
    async def test_duplicate_login_registration(self):
        """Тест регистрации с дублирующимся логином."""
        # Сначала создаем пользователя
        async with AsyncClient(base_url="http://test") as ac:
            await ac.post(
                "/api/v1/auth/register",
                json={
                    "login": "duplicatelogin",
                    "password": "TestPass123!"
                }
            )

        # Пытаемся создать пользователя с тем же логином
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/register",
                json={
                    "login": "duplicatelogin",
                    "password": "AnotherPass123!"
                }
            )

        assert response.status_code == 409
        data = response.json()
        assert "already exists" in data["detail"]

    @pytest.mark.asyncio
    async def test_weak_password_registration(self):
        """Тест регистрации со слабым паролем."""
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/register",
                json={
                    "login": "testuser",
                    "password": "weakpass"
                }
            )

        assert response.status_code == 422
        data = response.json()
        # Проверяем, что есть ошибки валидации пароля
        password_errors = [detail for detail in data["detail"] if "password" in str(detail).lower()]
        assert len(password_errors) > 0

    @pytest.mark.asyncio
    async def test_invalid_login_registration(self):
        """Тест регистрации с некорректным логином."""
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/register",
                json={
                    "login": "ab",  # слишком короткий
                    "password": "TestPass123!"
                }
            )

        assert response.status_code == 422
        data = response.json()
        # Проверяем, что есть ошибки валидации логина
        login_errors = [detail for detail in data["detail"] if "login" in str(detail).lower()]
        assert len(login_errors) > 0

    @pytest.mark.asyncio
    async def test_successful_login(self):
        """Тест успешного входа пользователя."""
        # Сначала регистрируем пользователя
        async with AsyncClient(base_url="http://test") as ac:
            await ac.post(
                "/api/v1/auth/register",
                json={
                    "login": "logintest",
                    "password": "TestPass123!"
                }
            )

        # Пытаемся войти
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/login",
                json={
                    "login": "logintest",
                    "password": "TestPass123!"
                }
            )

        assert response.status_code == 200
        data = response.json()
        assert data["message"] == "Authentication successful"

    @pytest.mark.asyncio
    async def test_invalid_login_credentials(self):
        """Тест входа с неверными учетными данными."""
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/login",
                json={
                    "login": "nonexistent",
                    "password": "wrongpass"
                }
            )

        assert response.status_code == 401
        data = response.json()
        assert "Invalid login or password" in data["detail"]

    @pytest.mark.asyncio
    async def test_login_wrong_password(self):
        """Тест входа с неверным паролем."""
        # Сначала регистрируем пользователя
        async with AsyncClient(base_url="http://test") as ac:
            await ac.post(
                "/api/v1/auth/register",
                json={
                    "login": "passwordtest",
                    "password": "TestPass123!"
                }
            )

        # Пытаемся войти с неверным паролем
        async with AsyncClient(base_url="http://test") as ac:
            response = await ac.post(
                "/api/v1/auth/login",
                json={
                    "login": "passwordtest",
                    "password": "WrongPass123!"
                }
            )

        assert response.status_code == 401
        data = response.json()
        assert "Invalid login or password" in data["detail"]
