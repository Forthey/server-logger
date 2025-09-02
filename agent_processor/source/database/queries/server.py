from database.queries import BasicQueries
from database.tables import ServerORM
from schemas import ServerAdd, Server


class ServerQueries:
    @staticmethod
    async def add_server(server: ServerAdd) -> Server | None:
        return await BasicQueries.insert(ServerORM, Server, **server.model_dump())

    @staticmethod
    async def get_server_by_ip(server_ip_address: str) -> Server | None:
        return await BasicQueries.select_one(
            ServerORM, Server,
            None,
            ServerORM.ip_address == server_ip_address
        )

    @staticmethod
    async def make_inactive(server_id: int) -> bool:
        return await BasicQueries.update(
            ServerORM, ServerORM.id,
            ServerORM.id == server_id,
            is_active=False
        )

    @staticmethod
    async def make_active(server_id: int) -> bool:
        return await BasicQueries.update(
            ServerORM, ServerORM.id,
            ServerORM.id == server_id,
            is_active=True
        )

    @staticmethod
    async def make_all_inactive() -> None:
        await BasicQueries.update(
            ServerORM, ServerORM.id,
            is_active=False
        )
