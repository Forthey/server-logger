from typing import Annotated

from fastapi import APIRouter, HTTPException, status, Response, Cookie, Depends, Request
from fastapi.security import OAuth2PasswordRequestForm, APIKeyHeader

from database.queries.user import get_user
from models.token_service import settings, Token
from models.user_service import AuthUser, user_service
from models.validators import password_validator
from models.validators.email import email_validator
from schemas import UserSecureDTO, UserAddDTO, UserLoginDTO

import database.queries.user as user_db

router = APIRouter(
    prefix="",
    tags=["user"],
)


@router.get("/me")
async def get_user_info(user: AuthUser) -> UserSecureDTO:
    return user


@router.get("/all")
async def get_users_info(user: AuthUser) -> list[UserSecureDTO]:
    if not user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a superuser"
        )

    return await user_service.get_all()


@router.post("/login")
async def login_user(user: UserLoginDTO, response: Response) -> Token:
    tokens: Token = await user_service.login(user.email, user.password)
    if not tokens:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Incorrect email or password",
            headers={"Authorization": "Bearer"},
        )
    response.set_cookie(
        "refresh_token",
        tokens.refresh_token,

        max_age=settings.jwt_refresh_token_expires_minutes * 60 * 1000,
        samesite="none", httponly=True, secure=True
    )

    return tokens


@router.post("/register")
async def register_user(user: UserAddDTO, current_user: AuthUser) -> int:
    if not (current_user.is_superuser and current_user.is_active):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User is not superuser or active",
        )

    error = password_validator(user.password)

    if error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=error,
        )

    error = email_validator(user.email)
    if error:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=error,
        )

    user_id = await user_db.add_user(user)

    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="User already exists",
        )

    return 0


@router.delete("/logout")
async def logout_user(refresh_token: Annotated[str, Cookie()], response: Response):
    await user_service.logout(refresh_token)
    response.delete_cookie("refresh_token", samesite="none", httponly=True, secure=True)


@router.patch("/change_status/{id}")
async def change_user_status(id: int, user: AuthUser) -> int:
    if not user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a superuser"
        )

    if not (await user_service.change_user_active_status(id)):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User {id} not found",
        )

    return 0


@router.patch("/refresh")
async def refresh_user_token(refresh_token: Annotated[str, Cookie()], response: Response) -> Token:
    # TODO добавить проверку на is_active у пользователя и обработать None

    tokens = await user_service.refresh(refresh_token)

    response.set_cookie("refresh_token", tokens.refresh_token,
                        max_age=settings.jwt_refresh_token_expires_minutes * 60 * 1000, httponly=True)

    return tokens


@router.post("/token")
async def login_via_oauth2(login_data: Annotated[OAuth2PasswordRequestForm, Depends()], response: Response) -> Token:
    return await login_user(UserLoginDTO(
        email=login_data.username, password=login_data.password
    ), response)


api_key_header = APIKeyHeader(name="X-Internal-Api-Key")
VALID_API_KEYS = {"svcA-key"}


def get_api_key(api_key: str = Depends(api_key_header)):
    if api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=403,
            detail="Доступ только для внутренних сервисов"
        )


@router.get("/internal/{user_id}", dependencies=[Depends(get_api_key)])
async def get_user_by_id(user_id: int) -> UserSecureDTO:
    user = await get_user(id=user_id)
    return user
