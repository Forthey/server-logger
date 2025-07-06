from sqlalchemy import select

from database.engine import async_session_factory
from database.queries import BasicQueries
from database.tables import ServerORM, DirectoryORM
from schemas import ServerAdd, Server, ServerWithDirectories


class ServerQueries:
    @staticmethod
    async def add_server(server: ServerAdd) -> Server | None:
        return await BasicQueries.insert(ServerORM, Server, **server.model_dump())

    @staticmethod
    async def get_servers(offset: int, limit: int) -> list[Server]:
        return await BasicQueries.select(
            ServerORM, Server,
            [ServerORM.is_active.desc(), ServerORM.created_at.desc()],
            offset, limit,
        )

    @staticmethod
    async def get_one_server(server_id: int) -> ServerWithDirectories | None:
        return await BasicQueries.select_one(
            ServerORM, ServerWithDirectories,
            [ServerORM.directories],
            ServerORM.id == server_id
        )

    @staticmethod
    async def get_server_by_directory(directory_id: int) -> Server | None:
        async with async_session_factory() as session:
            query = (
                select(ServerORM)
                .join(DirectoryORM)
                .where(DirectoryORM.id == directory_id)
            )

            result = (await session.execute(query)).scalar_one_or_none()

            return result
