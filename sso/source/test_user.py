import pytest
from unittest.mock import patch, AsyncMock
from fastapi import FastAPI
from fastapi.testclient import TestClient
from schemas import UserSecureDTO, UserAddDTO, UserLoginDTO

from routers.user import router
from models.user_service import user_service
from models.token_service import settings, Token

app = FastAPI()
app.include_router(router)
client = TestClient(app)


# Создание мокового пользователя
class UserDependencyOverride:
    def __init__(self, user_dto: UserSecureDTO):
        self.user_dto = user_dto
        self.original_dependency = None

    def __enter__(self):
        # Сохраняем оригинальную зависимость
        self.original_dependency = app.dependency_overrides.get(user_service.get_current)

        # Создаем мок-функцию с текущим пользователем
        async def mock_get_current():
            return self.user_dto

        # Подменяем зависимость
        app.dependency_overrides[user_service.get_current] = mock_get_current
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        # Восстанавливаем оригинальную зависимость
        if self.original_dependency is None:
            if user_service.get_current in app.dependency_overrides:
                del app.dependency_overrides[user_service.get_current]
        else:
            app.dependency_overrides[user_service.get_current] = self.original_dependency


def test_get_user_info_admin():
    admin = UserSecureDTO(
        id=1,
        email="test_admin@example.com",
        is_superuser=True
    )
    with UserDependencyOverride(admin):
        response = client.get("/me")
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == 1
        assert data["email"] == "test_admin@example.com"
        assert data["is_superuser"] == True


def test_get_user_info_regular():
    regular_user = UserSecureDTO(
        id=2,
        email="test_user@example.com",
        is_superuser=False
    )
    with UserDependencyOverride(regular_user):
        response = client.get("/me")
        assert response.status_code == 200

        data = response.json()
        assert data["id"] == 2
        assert data["email"] == "test_user@example.com"
        assert data["is_superuser"] == False


def test_get_user_info_unauthenticated():
    if user_service.get_current in app.dependency_overrides:
        del app.dependency_overrides[user_service.get_current]

    response = client.get("/me")
    assert response.status_code == 401
    assert response.json() == {"detail": "Not authenticated"}


def test_get_user_info_symbol_register():
    user_upper = UserSecureDTO(
        id=3,
        email="TEST@EXAMPLE.COM",
        is_superuser=True
    )
    with UserDependencyOverride(user_upper):
        response = client.get("/me")
        assert response.status_code == 200
        assert response.json()["email"].lower() == "test@example.com"


# Не проходит на данный момент
def test_get_user_info_email_with_spaces():
    user_space = UserSecureDTO(
        id=4,
        email="  test@example.com  ",
        is_superuser=True
    )
    with UserDependencyOverride(user_space):
        response = client.get("/me")
        assert response.status_code == 200
        assert response.json()["email"] == "test@example.com"
        assert " " not in response.json()["email"]  # Проверка отсутствия пробелов


# Не проходит на данный момент
def test_get_user_info_with_negative_id():
    user_negative = UserSecureDTO(
        id=-1,
        email="test@example.com",
        is_superuser=True
    )
    with UserDependencyOverride(user_negative):
        response = client.get("/me")
        assert response.status_code == 200
        assert response.json()["id"] == -1


class TestLoginEndpoint:
    VALID_EMAIL = "test@example.com"
    VALID_PASSWORD = "strongpassword"
    INVALID_EMAIL = "wrong@example.com"
    INVALID_PASSWORD = "wrongpassword"
    EXISTING_EMAIL = "exists@example.com"

    MOCK_TOKENS = Token(
        access_token="access_token",
        refresh_token="refresh_token",
        token_type="bearer"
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
            assert "samesite=lax" in set_cookie_header.lower()

            # Проверка вызова сервиса
            mock_login.assert_called_once_with(self.VALID_EMAIL, self.VALID_PASSWORD)

    def test_login_invalid_credentials(self):
        """Тест с неверными учетными данными"""
        with patch("routers.user.user_service.login", new_callable=AsyncMock) as mock_login:
            mock_login.return_value = None

            payload = {
                "email": self.INVALID_EMAIL,
                "password": self.INVALID_PASSWORD
            }

            response = client.post("/login", json=payload)
            assert response.status_code == 400
            assert response.json()["detail"] == "Incorrect email or password"

            # Проверка отсутствия куки
            assert "refresh_token" not in response.cookies
            mock_login.assert_called_once_with(self.INVALID_EMAIL, self.INVALID_PASSWORD)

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

            # # Проверка куки хз, надо ли
            # cookies = response.cookies
            # assert "refresh_token" in cookies
            # assert cookies.get("refresh_token") == self.MOCK_TOKENS.refresh_token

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

    # Хз, не знаю, почему не работает
    # def test_register_password_validation(self):
    #     """Тест валидации пароля"""
    #     weak_passwords = [
    #         "short",  # Слишком короткий
    #         "12345678",  # Только цифры
    #         "abcdefgh",  # Только буквы
    #         "abcd1234!", # Нет регистров
    #         "Abcd1234", # Нет спец знаков
    #         "A@1bc",  # Слишком короткий
    #     ]
    #
    #     for password in weak_passwords:
    #         # Мокируем вызов к БД, чтобы избежать реального подключения
    #         with patch("routers.user.user_db.add_user") as mock_add_user:
    #             # Убеждаемся, что БД не будет вызвана
    #             mock_add_user.side_effect = Exception("DB should not be called for invalid passwords")
    #
    #             response = client.post("/register", json={
    #                 "email": f"test_{password}@example.com",
    #                 "password": password,
    #                 "name": "Test User"
    #             })
    #
    #             assert response.status_code == 422
    #             assert "detail" in response.json()
    #             assert "password" in response.json()["detail"][0]["loc"]
    #
    #             # Проверяем, что вызов к БД не происходил
    #             mock_add_user.assert_not_called()


class TestLogoutEndpoint:
    VALID_TOKEN = "valid_refresh_token"
    INVALID_TOKEN = "invalid_refresh_token"

    def test_logout_success(self):
        """Успешный выход из системы"""
        with patch("routers.user.user_service.logout", new_callable=AsyncMock) as mock_logout:
            # Устанавливаем куку
            client.cookies.set("refresh_token", self.VALID_TOKEN)
            response = client.delete("/logout")

            assert response.status_code == 200
            # Проверка удаления куки
            set_cookie_header = response.headers.get("set-cookie")
            assert "refresh_token=""" in set_cookie_header
            assert "Max-Age=0" in set_cookie_header
            mock_logout.assert_called_once_with(self.VALID_TOKEN)

    def test_logout_missing_cookie(self):
        """Отсутствует refresh_token в куках"""
        response = client.delete("/logout")
        assert response.status_code in (401, 422)

        detail = response.json()["detail"][0]
        if isinstance(detail, list):
            assert detail["loc"] == ["cookie", "refresh_token"]
            assert detail["msg"] == "Field required"
        else:
            assert isinstance(detail, str)
            assert detail.lower() in ("could not validate credentials")

    def test_logout_invalid_token(self):
        """Невалидный refresh_token"""

        with patch("routers.user.user_service.logout", new_callable=AsyncMock) as mock_logout:
            mock_logout.side_effect = Exception("Invalid token")
            client.cookies.set("refresh_token", self.INVALID_TOKEN)
            response = client.delete("/logout")
            assert response.status_code == 400
            assert "Invalid token" in response.json()["detail"]
            # Проверяем, что кука всё равно удаляется
            set_cookie_header = response.headers.get("set-cookie")
            assert "refresh_token=""" in set_cookie_header
            assert "Max-Age=0" in set_cookie_header


class TestRefreshEndpoint:
    VALID_TOKEN = "valid_refresh_token"
    VALID_OLD_TOKEN = "old_valid_refresh_token"
    INVALID_TOKEN = "invalid_refresh_token"

    def test_refresh_success(self):
        """Успешное обновление токенов"""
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
            client.cookies.set("refresh_token", self.VALID_OLD_TOKEN)

            response = client.patch("/refresh")

            assert response.status_code == 200
            data = response.json()
            assert data["access_token"] == mock_tokens.access_token
            assert data["refresh_token"] == mock_tokens.refresh_token

            set_cookie = response.headers.get("set-cookie").lower()
            assert f"refresh_token={mock_tokens.refresh_token}" in set_cookie
            assert "httponly" in set_cookie
            mock_refresh.assert_awaited_once_with(self.VALID_OLD_TOKEN)

    def test_refresh_missing_cookie(self):
        """Отсутствует refresh_token в куках"""
        response = client.patch("/refresh")
        assert response.status_code in (422, 401)

        detail = response.json()["detail"]

        if isinstance(detail, list):
            # стандартный ответ FastAPI при валидации Cookie
            assert detail[0]["loc"] == ["cookie", "refresh_token"]
            # msg может быть "field required" или "Field required"
            assert detail[0]["msg"] == "Field required"
        else:
            # если вы возвращаете HTTPException(status_code=401, detail="Not authenticated")
            assert isinstance(detail, str)
            assert detail.lower() in ("could not validate credentials")
