from fastapi import APIRouter

from models.check_user_auth import AuthUser
from schemas import UserSecureDTO

router = APIRouter(
    prefix="/users",
    tags=["user"],
)


@router.get("/me")
async def get_user_info(user: AuthUser) -> UserSecureDTO:
    return user
