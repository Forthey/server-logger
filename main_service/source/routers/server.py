from fastapi import APIRouter, HTTPException, status

from database.queries import ServerQueries
from exceptions import HTTPNotFoundException, HTTPUnprocessableEntityException
from models.check_user_auth import AuthUser, AuthSuperUser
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


@router.delete("/{server_id}")
async def delete_server(user: AuthSuperUser, server_id: int) -> Server:
    server = await ServerQueries.delete_server(server_id)
    if server is None:
        raise HTTPUnprocessableEntityException(
            f"Server with id {server_id} not found or is active"
        )

    return server
