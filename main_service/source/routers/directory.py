from fastapi import APIRouter, HTTPException, status

from database.queries import DirectoryQueries, EventQueries, SettingsQueries
from models.check_user_auth import AuthUser
from schemas import DirectoryAdd, Directory, Event, SettingsAdd, SettingsWithMetadata

router = APIRouter(
    prefix="/dir",
    tags=["directory"]
)


@router.get("s")
async def get_directories(user: AuthUser, server_id: int, offset: int = 0, limit: int = 20) -> list[Directory]:
    return await DirectoryQueries.get_directories(server_id, offset, limit)


@router.post("")
async def add_directory(user: AuthUser, directory: DirectoryAdd) -> Directory:
    added_directory = await DirectoryQueries.add_directory(directory)
    if added_directory is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Server with id {directory.server_id} does not exist or directory with path {directory.path} has been already added"
        )
    return added_directory


@router.post("s")
async def add_directories(user: AuthUser, directories: list[DirectoryAdd]) -> list[Directory]:
    added_directories = await DirectoryQueries.add_directories(directories)
    if added_directories is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Some of the directories already exists or some of the servers not found"
        )

    return added_directories


@router.get("/{directory_id}/events")
async def get_directory_events(user: AuthUser, directory_id: int, offset: int = 0, limit: int = 20) -> list[Event]:
    return await EventQueries.get_events(directory_id, offset, limit)


@router.post("/track")
async def start_tracking_directory(user: AuthUser, settings: SettingsAdd) -> int:
    settings_id = await SettingsQueries.start_tracking_directory(user.id, settings)
    if settings_id is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Directory with id {settings.directory_id} does not exist or you are already tracking it"
        )

    return settings_id


@router.get("/track")
async def get_tracking_directories(user: AuthUser, server_id: int | None = None, offset: int = 0, limit: int = 20) -> \
        list[SettingsWithMetadata]:
    return await SettingsQueries.get_tracking_directories(user.id, server_id, offset, limit)
