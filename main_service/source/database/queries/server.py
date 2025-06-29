from database.queries import BasicQueries
from database.tables import ServerORM
from schemas import ServerAdd, Server, ServerWithDirectories


class ServerQueries:
    @staticmethod
    async def add_server(server: ServerAdd) -> int | None:
        return await BasicQueries.insert(ServerORM, ServerORM.id, **server.model_dump())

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
