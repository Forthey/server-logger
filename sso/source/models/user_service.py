from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from jwt import InvalidTokenError
from starlette import status

from models.token_service import token_service, Token
from models.hashing import verify_pwd

import database.queries.user as users_db
from schemas import UserSecureDTO

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/token")


class UserService:
    async def login(self, email: str, password: str) -> Token | None:
        user = await users_db.get_user(email=email, secure=False)

        if user is None:
            return None

        if not all((user.is_active, verify_pwd(password, user.password))):
            return None

        tokens: Token = token_service.generate_tokens(
            payload={
                "id": user.id,
                "username": user.email,
            },
        )
        return tokens

    async def get_current(self, token: Annotated[str, Depends(oauth2_scheme)]) -> UserSecureDTO:
        credentials_exception = HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"Authorization": "Bearer"},
        )
        try:
            payload = token_service.decode_access_token(token)
            user_id: int = payload.get("id")
            username: str = payload.get("username")
            if username is None or user_id is None:
                raise credentials_exception
        except InvalidTokenError:
            raise credentials_exception
        # TODO хранить залогированных юзеров в token_service (Redis)
        user = await users_db.get_user(email=username)

        if user is None :
            raise credentials_exception
        
        if not user.is_active:
            raise credentials_exception
        
        return user

    async def get_all(self) -> list[UserSecureDTO]:
        return await users_db.get_users()
    
    async def change_user_active_status(self, id: int) -> bool:
        try:
            await users_db.change_active_status(id)

            return True
        except:
            return False

    async def logout(self, token: str) -> bool:
        # TODO удалять refresh токен из из бд в token_service (Redis)
        return True

    async def refresh(self, token: str) -> Token:
        # TODO проверять валидность refresh токена - через бд в token_service (Redis)
        # TODO обновлять данные юзера из бд (Postgres) - на случай, если в токене устаревшие
        try:
            payload = token_service.decode_refresh_token(token)
            tokens: Token = token_service.generate_tokens(
                payload=payload
            )
            return tokens
        except InvalidTokenError as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
                headers={"Authorization": "Bearer"},
            )


user_service = UserService()

AuthUser = Annotated[UserSecureDTO, Depends(user_service.get_current)]
