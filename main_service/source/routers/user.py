import aiohttp

from typing import Annotated, Union
from fastapi import APIRouter, HTTPException, status, Header, Depends
from pydantic import ValidationError

from config import settings
from schemas import UserSecureDTO

router = APIRouter(
    prefix="/users",
    tags=["user"],
)


async def get_current_user(authorization: Annotated[Union[str, None], Header()]):
    if authorization is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated (header not presented)",
            headers={"Authorization": "Bearer"}
        )

    async with aiohttp.ClientSession() as session:
        async with session.get(settings.sso_url, headers={"Authorization", authorization}) as response:
            if response.status != 200:
                raise HTTPException(
                    status_code=response.status,
                    detail=response.text,
                    headers=response.headers
                )

            try:
                user = UserSecureDTO.model_validate_json(await response.json())
                return user
            except ValidationError as e:
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail="Unfortunately, we are unable to authenticate you due to an error on our server",
                )


AuthUser = Annotated[UserSecureDTO, Depends(get_current_user)]


@router.get("/me")
async def get_user_info(user: AuthUser) -> UserSecureDTO:
    return user
