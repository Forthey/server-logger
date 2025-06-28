from sqlalchemy.dialects.mysql import insert

from database.engine import async_session_factory
from database.queries import BasicQueries
from database.tables import DirectoryORM, EventORM
from schemas import Directory, DirectoryAdd


class DirectoryQueries:
    @staticmethod
    async def get_directories(server_id: int, offset: int, limit: int) -> list[Directory]:
        return await BasicQueries.select(
            DirectoryORM, Directory,
            [DirectoryORM.path.asc(), DirectoryORM.name.asc()],
            offset, limit,
            None,
            DirectoryORM.server_id == server_id
        )

    @staticmethod
    async def add_directory(directory: DirectoryAdd) -> int | None:
        return await BasicQueries.insert(DirectoryORM, DirectoryORM.id, **directory.model_dump())

    @staticmethod
    async def add_directories(directories: list[DirectoryAdd]) -> list[int] | None:
        return await BasicQueries.insert_multiple(DirectoryORM, DirectoryORM.id, *directories)
