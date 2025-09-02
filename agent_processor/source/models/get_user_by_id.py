import aiohttp

from config import settings
from logger import logger
from schemas.user import UserSecureDTO


async def get_user_by_id(user_id: int) -> UserSecureDTO | None:
    async with aiohttp.ClientSession() as session:
        async with session.get(f"{settings.sso_url}/internal/{user_id}", headers={"X-Internal-Api-Key": "svcA-key"}) as response:
            if response.status != 200:
                return None
            try:
                user = UserSecureDTO.model_validate(await response.json())
                return user
            except Exception as e:
                logger.error(e)
                return None
