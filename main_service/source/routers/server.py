from fastapi import APIRouter, HTTPException, status

from database.queries import ServerQueries
from exceptions import HTTPNotFoundException
from models.check_user_auth import AuthUser
from schemas import Server

router = APIRouter(
    prefix="/server",
    tags=["server"]
)


@router.get("s")
async def get_servers(user: AuthUser, offset: int = 0, limit: int = 20) -> list[Server]:
    return await ServerQueries.get_servers(offset, limit)


@router.get("")
async def get_server(user: AuthUser, server_id: int) -> Server:
    server = await ServerQueries.get_one_server(server_id)
    if server is None:
        raise HTTPNotFoundException(
            f"Server with id {server_id} not found"
        )
    return server
