from typing import Annotated

from fastapi import APIRouter, HTTPException, status, Response, Cookie, Depends
from fastapi.security import OAuth2PasswordRequestForm

from models.token_service import settings, Token
from models.user_service import AuthUser, user_service
from schemas import UserSecureDTO, UserAddDTO, UserLoginDTO

import database.queries.user as user_db

router = APIRouter(
    prefix="",
    tags=["user"],
)


@router.get("/me")
async def get_user_info(user: AuthUser) -> UserSecureDTO:
    return user


@router.post("/login")
async def login_user(user: UserLoginDTO, response: Response) -> Token:
    tokens: Token = await user_service.login(user.email, user.password)
    if not tokens:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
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
async def register_user(user: UserAddDTO, response: Response) -> Token:
    found_digit: bool = False
    found_letter: bool = False
    for ch in user.password:
        if ch.isdigit():
            found_digit = True
        elif ch.isalpha():
            found_letter = True
        if found_digit and found_letter:
            break
    if not found_digit or not found_letter:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Incorrect password",
        )

    user_id = await user_db.add_user(user)
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User already exists",
        )

    try:
        tokens = await login_user(user, response)
    except HTTPException:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="We are experiencing difficulties logging you in. Please try logging in yourself via /login.",
        )

    return tokens


@router.delete("/logout")
async def logout_user(refresh_token: Annotated[str, Cookie()], response: Response):
    await user_service.logout(refresh_token)
    response.delete_cookie("refresh_token", samesite="none", httponly=True, secure=True)


@router.patch("/refresh")
async def refresh_user_token(refresh_token: Annotated[str, Cookie()], response: Response) -> Token:
    tokens = await user_service.refresh(refresh_token)
    response.set_cookie("refresh_token", tokens.refresh_token,
                        max_age=settings.jwt_refresh_token_expires_minutes * 60 * 1000, httponly=True)

    return tokens


@router.post("/token")
async def login_via_oauth2(login_data: Annotated[OAuth2PasswordRequestForm, Depends()], response: Response) -> Token:
    return await login_user(UserLoginDTO(
        email=login_data.username, password=login_data.password
    ), response)
