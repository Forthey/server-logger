import asyncio
import json

import websockets
import logging

from pydantic import ValidationError
from websockets import ConnectionClosedOK
from websockets.asyncio.server import ServerConnection

from database.queries import ServerQueries, SettingsQueries, EventQueries
from models.search_keywords import search_keywords, KeywordSearchResult
from schemas import ServerAdd, Server, SettingsWithMetadata, SettingsAgentDTO, EventAdd
from schemas.agent import FileDumpDTO, InitialRequestDTO


class ServerConnectionWithMetadata:
    def __init__(self, connection: ServerConnection, server: Server):
        self.connection = connection
        self.server = server


class WebSocketConnectionsHandler:
    def __init__(self):
        self.__ws_connections: dict[int, ServerConnectionWithMetadata] = {}
        self.lock = asyncio.Lock()

    async def __get_key_via_ip(self, server_ip_address: str) -> int | None:
        async with self.lock:
            for key in self.__ws_connections:
                if self.__ws_connections[key].server.ip_address == server_ip_address:
                    return key
            return None

    async def __handle_connection_closed(self, server_ip_address: str | None = None, server_id: int | None = None):
        if server_id is None:
            server_id = await self.__get_key_via_ip(server_ip_address)
            if server_id is None:
                return

        async with self.lock:
            del self.__ws_connections[server_id]
        await ServerQueries.make_inactive(server_id)
        logging.info(f"Connection with {server_ip_address} closed")

    async def __handle_first_message(self, message: str, websocket: ServerConnection):
        request = InitialRequestDTO.model_validate_json(message)
        if request.secret_key != "secret which will be added later":
            await websocket.close(
                code=1008,
                reason="Not authenticated"
            )
            return
        logging.info(f"FAKE New connection from {request.ip}")

        server = await ServerQueries.get_server_by_ip(request.ip)
        if server is not None:
            await ServerQueries.make_active(server.id)
        else:
            new_server = ServerAdd(
                ip_address=request.ip,
                is_active=True,
            )
            server = await ServerQueries.add_server(new_server)
            if server is None:
                await websocket.close(
                    code=1013,
                    reason="Something weird happened, please try again later"
                )
                return

        settings_list: list[SettingsWithMetadata] = await SettingsQueries.get_tracking_directories(server.id, 0, 1000)

        data = {
            "server_id": server.id,
            "data": list(map(lambda settings: SettingsAgentDTO(
                id=settings.id,
                directory_id=settings.directory_id,
                directory_path=settings.directory.path,
                keywords=settings.keywords,
                file_extensions=settings.file_extensions,
                operation="INSERT",
            ).model_dump(), settings_list))
        }
        await websocket.send(json.dumps(data))

        async with self.lock:
            self.__ws_connections[server.id] = ServerConnectionWithMetadata(websocket, server)

    async def __handle_data_sent(self, data: str, websocket: ServerConnection):
        try:
            file_data = FileDumpDTO.model_validate_json(data)

            settings_list: list[SettingsWithMetadata] = \
                await SettingsQueries.get_directory_tracking_settings(file_data.directory_id)
            for settings in settings_list:
                found_keywords: list[KeywordSearchResult] = search_keywords(file_data.dump, settings.keywords)

                for kw_s_result in found_keywords:
                    event_add = EventAdd(
                        settings_id=settings.id,
                        filename=file_data.filename,
                        keyword=kw_s_result.keyword,
                        line=kw_s_result.line,
                        line_number=kw_s_result.line_number,
                    )
                    event = await EventQueries.add_event(event_add)
                    if event is None:
                        await websocket.close(
                            code=1007,
                            reason=f"Directory with id {settings.directory_id} does not exist"
                        )
                        return
        except ValidationError as e:
            await websocket.close(
                code=1007,
                reason=str(e)
            )

    async def send_message(self, server_id: int, message: str) -> bool:
        try:
            async with self.lock:
                if server_id not in self.__ws_connections:
                    return False

                connection = self.__ws_connections[server_id].connection
            await connection.send(message)
            return True
        except ConnectionClosedOK:
            await self.__handle_connection_closed(server_id=server_id)
            return False
        except Exception as e:
            logging.error(e)
            return False

    async def handle(self, websocket: ServerConnection):
        try:
            ip_address = websocket.remote_address[0]
            is_first_message = True
            logging.info(f"New connection from {ip_address}, port {websocket.remote_address[1]}")

            async for message in websocket:
                if is_first_message:
                    await self.__handle_first_message(message, websocket)
                    is_first_message = False
                else:
                    await self.__handle_data_sent(message, websocket)

        except ConnectionClosedOK:
            await self.__handle_connection_closed(websocket.remote_address[0])
        except Exception as e:
            logging.error(e)

    async def run(self, port: int) -> None:
        async with websockets.serve(self.handle, "0.0.0.0", port) as server:
            await server.serve_forever()
