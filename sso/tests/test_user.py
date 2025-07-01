import pytest
from unittest.mock import patch, AsyncMock
from fastapi.testclient import TestClient


from schemas import UserSecureDTO

from routers import user
from models.user_service import user_service
from models.token_service import settings, Token

from source.main import app

client = TestClient(app)


def test_get_user_info_success():
    """Успешное получение информации о пользователе"""

    mock_user = UserSecureDTO(
        id=1,
        email="test@example.com",
        is_superuser=True
    )

    async def override_get_current():
        return mock_user

    # Подмена Depends
    app.dependency_overrides[user_service.get_current] = override_get_current

    response = client.get("/me")

    assert response.status_code == 200
    data = response.json()
    assert data["id"] == mock_user.id
    assert data["email"] == mock_user.email

    # Очистка overrides
    app.dependency_overrides.clear()


def test_get_user_info_unauthorized():
    """Попытка доступа без токена"""
    with client:
        response = client.get("/me")
        assert response.status_code == 401
        assert "WWW-Authenticate" in response.headers


class TestLoginAndRegisterEndpoint:
    VALID_EMAIL = "test@example.com"
    VALID_PASSWORD = "Test_pass_1"
    INVALID_EMAIL = "wrong@example.com"
    INVALID_PASSWORD = "wrongpassword"
    EXISTING_EMAIL = "exists@example.com"

    MOCK_TOKENS = Token(
        access_token="access_token",
        refresh_token="refresh_token",
        token_type="token_type"
    )

    def test_login_success(self):
        """Тест успешной аутентификации"""
        # Мокаем сервис
        with patch("routers.user.user_service.login", new_callable=AsyncMock) as mock_login:
            mock_login.return_value = self.MOCK_TOKENS

            payload = {
                "email": self.VALID_EMAIL,
                "password": self.VALID_PASSWORD
            }

            response = client.post("/login", json=payload)
            assert response.status_code == 200

            data = response.json()
            assert data["access_token"] == "access_token"
            assert data["refresh_token"] == "refresh_token"

            # Проверка куки
            cookies = response.cookies
            assert "refresh_token" in cookies
            assert cookies.get("refresh_token") == "refresh_token"

            # Проверка параметров безопасности куки
            set_cookie_header = response.headers.get("set-cookie")
            assert "httponly" in set_cookie_header.lower()


            # Проверка вызова сервиса
            mock_login.assert_called_once_with(self.VALID_EMAIL, self.VALID_PASSWORD)

    def test_login_invalid_credentials(self):
        """Тест с неверными учетными данными"""
        with patch("routers.user.user_service.login", new_callable=AsyncMock) as mock_login:
            mock_login.return_value = None

            payload = {
                "email": self.VALID_EMAIL,
                "password": self.INVALID_PASSWORD
            }

            response = client.post("/login", json=payload)
            assert response.status_code == 400
            assert response.json()["detail"] == "Incorrect email or password"

            # Проверка отсутствия куки
            assert "refresh_token" not in response.cookies
            mock_login.assert_called_once_with(self.VALID_EMAIL, self.INVALID_PASSWORD)

    def test_login_with_space(self):
        """Тест с email с пробелами"""
        with patch("routers.user.user_service.login", new_callable=AsyncMock) as mock_login:
            mock_login.return_value = self.MOCK_TOKENS

            payload = {
                "email": "  test@example.com  ",
                "password": self.VALID_PASSWORD
            }

            response = client.post("/login", json=payload)

            assert response.status_code == 200

            mock_login.assert_called_once()

            args = mock_login.call_args

            assert args[0] == ("test@example.com", "Test_pass_1")  # Без пробелов

    def test_login_with_register(self):
        """Тест с учетом регистра"""
        with patch("routers.user.user_service.login", new_callable=AsyncMock) as mock_login:
            mock_login.return_value = self.MOCK_TOKENS

            payload = {
                "email": "TEST@EXAMPLE.COM",
                "password": "TESTPASSWORD"
            }
            response = client.post("/login", json=payload)
            assert response.status_code == 200
            mock_login.assert_called_once()
            args = mock_login.call_args
            assert args[0] == ("test@example.com", "TESTPASSWORD")

    def test_login_missing_fields(self):
        """Тест с отсутствующими полями"""
        # Без email
        response = client.post("/login", json={"password": self.VALID_PASSWORD})
        assert response.status_code == 422
        # Без пароля
        response = client.post("/login", json={"email": self.VALID_EMAIL})
        assert response.status_code == 422

        # Пустое тело
        response = client.post("/login", json={})
        assert response.status_code == 422

    def test_register_success(self):
        """Тест успешной регистрации"""
        with (
            patch("routers.user.user_db.add_user", new_callable=AsyncMock) as mock_add_user,
            patch("routers.user.login_user", new_callable=AsyncMock) as mock_login_user
        ):
            # Мокируем ответы
            mock_add_user.return_value = 1  # Новый ID пользователя
            mock_login_user.return_value = self.MOCK_TOKENS

            # Данные для регистрации
            payload = {
                "email": self.VALID_EMAIL,
                "password": self.VALID_PASSWORD
            }

            response = client.post("/register", json=payload)
            assert response.status_code == 200

            # Проверка токенов в ответе
            data = response.json()
            assert data["access_token"] == self.MOCK_TOKENS.access_token
            assert data["refresh_token"] == self.MOCK_TOKENS.refresh_token

            # Проверка вызовов
            mock_add_user.assert_called_once()
            mock_login_user.assert_called_once()

    def test_register_existing_user(self):
        """Тест регистрации существующего пользователя"""
        with patch("routers.user.user_db.add_user") as mock_add_user:
            mock_add_user.return_value = None  # Пользователь уже существует

            payload = {
                "email": self.EXISTING_EMAIL,
                "password": self.VALID_PASSWORD
            }

            response = client.post("/register", json=payload)
            assert response.status_code == 400
            assert response.json() == {"detail": "User already exists"}

            # Проверка отсутствия куки
            assert "refresh_token" not in response.cookies

    def test_register_missing_fields(self):
        """Тест отсутствия обязательных полей"""
        # Без email
        response = client.post("/register", json={
            "password": self.VALID_PASSWORD,
        })
        assert response.status_code == 422

        # Без пароля
        response = client.post("/register", json={
            "email": self.VALID_EMAIL,
        })
        assert response.status_code == 422

    def test_register_email_with_space(self):
        """Тест регистрации с пробелами"""
        with (
            patch("routers.user.user_db.add_user", new_callable=AsyncMock) as mock_add_user,
            patch("routers.user.login_user", new_callable=AsyncMock) as mock_login_user
        ):
            # Мокируем ответы
            mock_add_user.return_value = 1  # Новый ID пользователя
            mock_login_user.return_value = self.MOCK_TOKENS

            # Данные для регистрации
            payload = {
                "email": "  test@example.com  ",
                "password": self.VALID_PASSWORD
            }

            response = client.post("/register", json=payload)
            assert response.status_code == 200
            arg = mock_login_user.call_args.args[0].email
            print(arg)
            assert arg == ("test@example.com")  # Без пробелов

    def test_register_email_with_register(self):
        """Тест регистрации без учета регистра на email"""
        with (
            patch("routers.user.user_db.add_user", new_callable=AsyncMock) as mock_add_user,
            patch("routers.user.login_user", new_callable=AsyncMock) as mock_login_user
        ):
            # Мокируем ответы
            mock_add_user.return_value = 1  # Новый ID пользователя
            mock_login_user.return_value = self.MOCK_TOKENS

            # Данные для регистрации
            payload = {
                "email": "TEST@EXAMPLE.COM",
                "password": self.VALID_PASSWORD
            }

            response = client.post("/register", json=payload)
            assert response.status_code == 200
            arg = mock_login_user.call_args.args[0].email
            print(arg)
            assert arg == ("test@example.com")  # Без пробелов

    def test_register_password_validation(self):
        """Тест валидации пароля"""

        with (
            patch("routers.user.user_db.add_user", new_callable=AsyncMock) as mock_add_user,
            patch("routers.user.login_user", new_callable=AsyncMock) as mock_login_user
        ):
            # Мокируем ответы
            mock_add_user.return_value = 1  # Новый ID пользователя
            mock_login_user.return_value = self.MOCK_TOKENS

            weak_passwords = [
                "short",  # Слишком короткий
                "test"*10 , # Слишком длинный
                "12345678",  # Только цифры
                "abcdefgh",  # Только буквы
                "test1@",  # Запрещенный символ
            ]
            for password in weak_passwords:
                # Данные для регистрации
                payload = {
                    "email": self.VALID_EMAIL,
                    "password": password
                }

                response = client.post("/register", json=payload)
                assert response.status_code == 422


    def test_register_email_validation(self):
        """Тест валидации почты"""

        with (
            patch("routers.user.user_db.add_user", new_callable=AsyncMock) as mock_add_user,
            patch("routers.user.login_user", new_callable=AsyncMock) as mock_login_user
        ):
            # Мокируем ответы
            mock_add_user.return_value = 1  # Новый ID пользователя
            mock_login_user.return_value = self.MOCK_TOKENS

            incorrect_emails = [
                "emai,l@ex.com",
                "emai:l@ex.com",
                "email@@ex.com",
                "emai;l@ex.com",
                ".email@ex.com",
                "email.@ex.com",
                "emai..l@ex.com",
                "a"*65+"ex.com",
                "email@e!x.com",
                "email@e/x.com",
                "email@ex..com",
                "email@ex",
                "email@.com",
                "email@com"
            ]
            for email in incorrect_emails:
                # Данные для регистрации
                payload = {
                    "email": email,
                    "password": self.VALID_PASSWORD
                }

                response = client.post("/register", json=payload)
                assert response.status_code == 422

def test_logout_success():
    """Успешный выход из системы"""
    valid_token = "valid_refresh_token"
    with patch("routers.user.user_service.logout", new_callable=AsyncMock) as mock_logout:
        # Устанавливаем куку
        client.cookies.set("refresh_token", valid_token)
        response = client.delete("/logout")

        assert response.status_code == 200
        # Проверка удаления куки
        set_cookie_header = response.headers.get("set-cookie")
        assert "refresh_token=""" in set_cookie_header
        assert "Max-Age=0" in set_cookie_header
        mock_logout.assert_called_once_with(valid_token)
    """Отказ в доступе к функциям при выходе"""
    response_out = client.patch("/refresh")
    assert response_out.status_code == 401


def test_refresh_success():
    """Успешное обновление токенов"""
    valid_old_token = "old_valid_refresh_token"
    mock_tokens = Token(
        access_token="new_access_token",
        refresh_token="new_refresh_token",
        token_type="bearer"
    )

    with (
        patch("routers.user.user_service.refresh", new_callable=AsyncMock) as mock_refresh,
        client,
    ):
        mock_refresh.return_value = mock_tokens
        client.cookies.set("refresh_token", valid_old_token)

        response = client.patch("/refresh")

        assert response.status_code == 200
        data = response.json()
        assert data["access_token"] == mock_tokens.access_token
        assert data["refresh_token"] == mock_tokens.refresh_token

        set_cookie = response.headers.get("set-cookie").lower()
        assert f"refresh_token={mock_tokens.refresh_token}" in set_cookie
        assert "httponly" in set_cookie
        mock_refresh.assert_awaited_once_with(valid_old_token)
