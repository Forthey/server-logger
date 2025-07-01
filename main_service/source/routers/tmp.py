from fastapi import APIRouter, HTTPException, status

from database.queries import ServerQueries, EventQueries
from models.check_user_auth import AuthUser
from schemas import ServerAdd, EventAdd, Server, Event

router = APIRouter(
    prefix="/tmp",
    tags=["temporary"]
)


@router.post("/add_server")
async def add_server(user: AuthUser, server: ServerAdd) -> Server:
    added_server = await ServerQueries.add_server(server)
    if added_server is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Server with ip {server.ip_address} already exists"
        )
    return added_server


@router.post("/add_event")
async def add_event(user: AuthUser, event: EventAdd) -> Event:
    added_event = await EventQueries.add_event(event)
    if added_event is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Directory with id {event.directory_id} does not exist"
        )
    return added_event
