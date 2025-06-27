from typing import Annotated, Union

import aiohttp
from fastapi import Header, HTTPException, status, Depends
from pydantic import ValidationError

from config import settings
from schemas import UserSecureDTO


async def get_current_user(x_authorization: Annotated[str, Header(...)]) -> UserSecureDTO:
    if x_authorization is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated (header not presented)",
            headers={"Authorization": "Bearer"}
        )

    async with aiohttp.ClientSession() as session:
        async with session.get(f"{settings.sso_url}/me", headers={"Authorization": x_authorization}) as response:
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
