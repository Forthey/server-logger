from typing import Annotated

import aiohttp
from fastapi import Header, HTTPException, status, Depends
from fastapi.security import OAuth2PasswordBearer
from pydantic import ValidationError

from config import settings
from schemas import UserSecureDTO

oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"http://{settings.sso_host}:{settings.sso_port}/token")


async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]) -> UserSecureDTO:
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{settings.sso_url}/me", headers={"Authorization": f"Bearer {token}"}) as response:
            if response.status != 200:
                raise HTTPException(
                    status_code=response.status,
                    detail=await response.text(),
                )
            try:
                user = UserSecureDTO.model_validate(await response.json())
                return user
            except ValidationError as e:
                print(e)
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Unfortunately, we are unable to authenticate you due to an error on our server",
                )


AuthUser = Annotated[UserSecureDTO, Depends(get_current_user)]


def get_current_superuser(user: AuthUser) -> UserSecureDTO:
    if not user.is_superuser:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not enough permissions",
        )
    return user


AuthSuperUser = Annotated[UserSecureDTO, Depends(get_current_superuser)]
