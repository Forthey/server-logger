from fastapi import APIRouter, HTTPException, status

from database.queries import ServerQueries
from models.check_user_auth import AuthUser
from schemas import ServerAdd, Server

router = APIRouter(
    prefix="/server",
    tags=["server"]
)


@router.get("/")
async def get_servers(user: AuthUser, offset: int = 0, limit: int = 20) -> list[Server]:
    return await ServerQueries.get_servers(offset, limit)


@router.get("/{server_id}")
async def get_server(user: AuthUser, server_id: int) -> Server:
    server = await ServerQueries.get_one_server(server_id)
    if server is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Server with id {server_id} not found"
        )
    return server
