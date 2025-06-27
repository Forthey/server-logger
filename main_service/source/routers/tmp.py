from fastapi import APIRouter, HTTPException, status

from database.queries import ServerQueries, EventQueries
from schemas import ServerAdd, EventAdd

router = APIRouter(
    prefix="/tmp",
    tags=["temporary"]
)


@router.post("/add_server")
async def add_server(server: ServerAdd) -> int:
    server_id = await ServerQueries.add_server(server)
    if server_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Server already exists"
        )
    return server_id


@router.post("/add_event")
async def add_event(event: EventAdd) -> int:
    event_id = await EventQueries.add_event(event)
    if event_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Event already exists"
        )
    return event_id
