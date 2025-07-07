from sqlalchemy import delete

from database.engine import async_session_factory
from database.queries import BasicQueries
from database.tables import DirectoryORM
from schemas import Directory, DirectoryAdd, DirectoryUpdate


class DirectoryQueries:
    @staticmethod
    async def get_directories(server_id: int, offset: int, limit: int) -> list[Directory]:
        return await BasicQueries.select(
            DirectoryORM, Directory,
            [DirectoryORM.path.asc()],
            offset, limit,
            None,
            DirectoryORM.server_id == server_id
        )

    @staticmethod
    async def add_directory(directory: DirectoryAdd) -> Directory | None:
        return await BasicQueries.insert(DirectoryORM, Directory, **directory.model_dump())

    @staticmethod
    async def add_directories(directories: list[DirectoryAdd]) -> list[Directory] | None:
        return await BasicQueries.insert_bulk(DirectoryORM, Directory, *directories)

    @staticmethod
    async def update_directory(directory_id: int, directory: DirectoryUpdate) -> Directory | None:
        update_dict: dict[str, any] = {}
        for key, value in directory.model_dump().items():
            if value is not None:
                update_dict[key] = value

        result = await BasicQueries.update(
            DirectoryORM, Directory,
            DirectoryORM.id == directory_id,
            **update_dict
        )

        return result[0] if result else None

    @staticmethod
    async def delete_directory(directory_id: int) -> Directory | None:
        return await BasicQueries.delete(DirectoryORM, Directory, DirectoryORM.id == directory_id)
