from fastapi import APIRouter, BackgroundTasks

from database.queries import DirectoryQueries, EventQueries, SettingsQueries, ServerQueries
from exceptions import HTTPUnprocessableEntityException, HTTPNotFoundException
from models.check_user_auth import AuthUser, AuthSuperUser
from rabbitmq.rabbitmq_publisher import RabbitMQPublisher
from schemas import DirectoryAdd, Directory, Event, SettingsAdd, Settings, SettingsUpdate, Server, DirectoryUpdate, \
    SettingsWithMetadata, SettingsLight
from schemas.rabbitmq import DirectoryChangeInfo, SettingsChangeInfo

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
        raise HTTPUnprocessableEntityException(
            f"Server with id {directory.server_id} does not exist or directory with path {directory.path} has been already added"
        )
    return added_directory


@router.patch("/{directory_id}")
async def update_directory(user: AuthUser, directory_id: int, directory: DirectoryUpdate,
                           background_tasks: BackgroundTasks) -> Directory:
    updated_directory = await DirectoryQueries.update_directory(directory_id, directory)
    if updated_directory is None:
        raise HTTPNotFoundException(
            f"Directory with id {directory_id} does not exist or directory with path {directory.path} has been already added"
        )

    rabbitmq_publisher = RabbitMQPublisher()
    background_tasks.add_task(rabbitmq_publisher.publish_directories_changes,
                              DirectoryChangeInfo(**updated_directory.model_dump()))

    return updated_directory


@router.delete("/{directory_id}")
async def delete_directory(user: AuthSuperUser, directory_id: int, background_tasks: BackgroundTasks) -> Directory:
    directory = await DirectoryQueries.delete_directory(directory_id)
    if directory is None:
        raise HTTPNotFoundException(
            f"Directory with id {directory_id} does not exist"
        )

    rabbitmq_publisher = RabbitMQPublisher()
    background_tasks.add_task(rabbitmq_publisher.publish_directories_changes,
                              DirectoryChangeInfo(**directory.model_dump()))

    return directory


@router.post("s")
async def add_directories(user: AuthUser, directories: list[DirectoryAdd]) -> list[Directory]:
    added_directories = await DirectoryQueries.add_directories(directories)
    if added_directories is None:
        raise HTTPUnprocessableEntityException(
            "Some of the directories already exists or some of the servers not found"
        )

    return added_directories


@router.get("/{directory_id}/events")
async def get_directory_events(user: AuthUser, directory_id: int, offset: int = 0, limit: int = 20) -> list[Event]:
    return await EventQueries.get_events_by_directory(user.id, directory_id, offset, limit)


@router.post("/track")
async def start_tracking_directory(user: AuthUser, settings: SettingsAdd,
                                   background_tasks: BackgroundTasks) -> Settings:
    if settings.keywords is not None and len(settings.keywords) != len(set(settings.keywords)):
        raise HTTPUnprocessableEntityException(
            f"Keywords list has duplicates"
        )
    if settings.file_extensions is not None and len(settings.file_extensions) != len(set(settings.file_extensions)):
        raise HTTPUnprocessableEntityException(
            f"Extensions list has duplicates"
        )

    added_settings = await SettingsQueries.start_tracking_directory(user.id, settings)
    if added_settings is None:
        raise HTTPUnprocessableEntityException(
            f"Directory with id {settings.directory_id} does not exist or you are already tracking it"
        )

    server: Server = await ServerQueries.get_server_by_directory(settings.directory_id)
    rabbitmq_publisher = RabbitMQPublisher()
    background_tasks.add_task(rabbitmq_publisher.publish_settings_changes,
                              SettingsChangeInfo(server_id=server.id))

    return added_settings


@router.patch("/{directory_id}/track")
async def update_tracking_directory(user: AuthUser, directory_id: int, settings: SettingsUpdate,
                                    background_tasks: BackgroundTasks) -> SettingsLight:
    if settings.keywords is not None and len(settings.keywords) != len(set(settings.keywords)):
        raise HTTPUnprocessableEntityException(
            f"Keywords list has duplicates"
        )
    if settings.file_extensions is not None and len(settings.file_extensions) != len(set(settings.file_extensions)):
        raise HTTPUnprocessableEntityException(
            f"Extensions list has duplicates"
        )

    updated_settings = await SettingsQueries.update_tracking_settings(user.id, directory_id, settings)
    if updated_settings is None:
        raise HTTPUnprocessableEntityException(
            f"Directory with id {directory_id} does not exist or you are not tracking it"
        )

    server: Server = await ServerQueries.get_server_by_directory(directory_id)
    rabbitmq_publisher = RabbitMQPublisher()
    background_tasks.add_task(rabbitmq_publisher.publish_settings_changes,
                              SettingsChangeInfo(server_id=server.id))

    return updated_settings


@router.get("/track")
async def get_tracking_directory(user: AuthUser, directory_id: int) -> SettingsWithMetadata:
    result = await SettingsQueries.get_tracking_directory(user.id, directory_id)
    if result is None:
        raise HTTPNotFoundException(
            f"Directory with id {directory_id} does not exist"
        )

    return result


@router.delete("/{directory_id}/track")
async def stop_tracking_directory(user: AuthUser, directory_id: int,
                                  background_tasks: BackgroundTasks) -> SettingsLight:
    settings = await SettingsQueries.stop_tracking_directory(user.id, directory_id)
    if settings is None:
        raise HTTPUnprocessableEntityException(
            f"Directory with id {directory_id} does not exist or you are not tracking it"
        )

    server: Server = await ServerQueries.get_server_by_directory(directory_id)
    rabbitmq_publisher = RabbitMQPublisher()
    background_tasks.add_task(rabbitmq_publisher.publish_settings_changes,
                              SettingsChangeInfo(server_id=server.id))

    return settings
