import asyncio
import secrets
import traceback

from grpc import StatusCode
from grpc.aio import AioRpcError, ServicerContext, AbortError

import grpc_files.agents_pb2_grpc as agents_grpc
import grpc_files.agents_pb2 as pb
from database.queries import ServerQueries, SettingsQueries, EventQueries
from database.queries.directory import DirectoryQueries
from logger import logger
from models.get_user_by_id import get_user_by_id
from models.rabbitmq_publisher import RabbitMQPublisher
from models.search_keywords import search_keywords, KeywordSearchResult
from queue_manager import QueueManager
from schemas import ServerAdd, Server, SettingsWithMetadata, EventAdd, MessageDTO
from schemas.agent import FileDumpDTO


class AgentConnection:
    def __init__(self, server: Server):
        self.server = server


class AgentsProcessor(agents_grpc.AgentsServicer):
    def __init__(self, access_secret_key: str):
        self.access_secret_key = access_secret_key

        self.__active_agent_connections: dict[str, AgentConnection] = {}
        self.__ip_to_token: dict[str, str] = {}

        self.queue_manager = QueueManager()

    @staticmethod
    def __extract_ip(context: ServicerContext) -> str | None:
        peer = context.peer()
        if not (peer.startswith('ipv4:') or peer.startswith('ipv6:')):
            return None

        ip_port = peer.split(':', 1)[1]
        ip = ip_port.rsplit(':', 1)[0]
        return ip

    @staticmethod
    def __extract_access_token(context: ServicerContext) -> str | None:
        metadata = dict(context.invocation_metadata())
        token = metadata.get("authorization", None)
        if not token:
            context.abort(StatusCode.UNAUTHENTICATED, "Missing token")

        if not token.startswith('Bearer '):
            context.abort(StatusCode.UNAUTHENTICATED, "Invalid token format")

        return token.split(' ')[1]

    def __validate_auth(self, token: str, ip_address: str | None, action: str) -> bool:
        if ip_address is None:
            return False

        logger.info(
            f"Agent with ip = {ip_address} "
            f"{action}"
        )

        real_token = self.__ip_to_token.get(ip_address)
        if real_token is None or not secrets.compare_digest(real_token, token):
            return False

        return True

    def __handle_connection_closed(self, ip_address: str):
        token = self.__ip_to_token.pop(ip_address, None)
        if token is None:
            return

        agent_connection = self.__active_agent_connections.pop(token, None)
        if agent_connection is None:
            logger.warning(
                f"Could not find token ip {ip_address} (token {token}) in active agent connections, though it should be presented there")
            return

        self.queue_manager.delete(f"settings_changes_server_{agent_connection.server.id}")

        asyncio.run_coroutine_threadsafe(
            ServerQueries.make_inactive(agent_connection.server.id),
            loop=asyncio.get_event_loop()
        )
        logger.info(f"Connection with {ip_address} closed")

    async def DeclareExistence(self, request: pb.DeclareExistenceRequest,
                               context: ServicerContext) -> pb.DeclareExistenceResponse:
        ip_address = self.__extract_ip(context)
        if ip_address is None:
            logger.warning(f"gRPC forgot to add valid ip address to peer {context.peer()}, access denied")
            return pb.DeclareExistenceResponse(
                access_granted=False, token=None
            )

        if ip_address in self.__ip_to_token:
            logger.warning(
                f"Receive new agent connection from the {ip_address}, the connection to which is already established, access denied"
            )
            return pb.DeclareExistenceResponse(
                access_granted=False, token=None
            )

        try:
            logger.info(
                f"Agent with ip = {ip_address} (Alias: {request.alias}) "
                f"declaring its existence"
            )
            if request.secret_key != self.access_secret_key:
                logger.warning(
                    f"Agent with ip = {ip_address} (Alias: {request.alias}) "
                    f"has invalid key, access denied"
                )
                context.set_code(StatusCode.PERMISSION_DENIED)
                return pb.DeclareExistenceResponse(
                    access_granted=False, token=None
                )

            server: Server = await ServerQueries.get_server_by_ip(ip_address)
            if server is not None:
                await ServerQueries.make_active(server.id)
            else:
                new_server = ServerAdd(
                    ip_address=ip_address,
                    is_active=True,
                )
                server = await ServerQueries.add_server(new_server)
                if server is None:
                    logger.error(
                        f"Agent with ip = {ip_address} (Alias: {request.alias}) "
                        f"triggered undefined behaviour, access denied"
                    )
                    context.set_code(StatusCode.INTERNAL)
                    return pb.DeclareExistenceResponse(
                        access_granted=False,
                        token=None
                    )

            token = secrets.token_hex(nbytes=16)

            self.__active_agent_connections[token] = AgentConnection(server)
            self.__ip_to_token[ip_address] = token

            logger.info(
                f"Agent with ip = {ip_address} (Alias: {request.alias}) "
                f"has valid key, access granted"
            )
            return pb.DeclareExistenceResponse(
                access_granted=True,
                token=token
            )
        except AioRpcError:
            logger.warning(f"Agent with ip = {context.peer()} aborted connection")
            self.__handle_connection_closed(ip_address)
        except Exception as e:
            context.set_code(StatusCode.INTERNAL)
            logger.error(f"Error during RPC DeclareExistence:\n{traceback.format_exc()}")
            self.__handle_connection_closed(ip_address)

    async def AddSettingsSubscribe(self, request, context: ServicerContext) -> pb.SettingsList:
        ip_address = self.__extract_ip(context)
        try:
            token = self.__extract_access_token(context)
            if not self.__validate_auth(token, ip_address, "subscribing to settings"):
                await context.abort(StatusCode.UNAUTHENTICATED)

            agent_connection: AgentConnection = self.__active_agent_connections[token]
            while True:
                settings_list: list[SettingsWithMetadata] = await SettingsQueries.get_tracking_directories(
                    agent_connection.server.id
                )

                response = pb.SettingsList()
                for settings in settings_list:
                    response.settings.append(pb.Settings(
                        id=settings.id,
                        directory_id=settings.directory_id,
                        directory_path=settings.directory.path,
                        keywords=settings.keywords,
                        file_extensions=settings.file_extensions
                    ))

                yield response

                queue_name = f"settings_changes_server_{agent_connection.server.id}"
                self.queue_manager.create_queue(queue_name)
                await self.queue_manager.subscribe(queue_name)
        except AioRpcError:
            logger.warning(f"Agent with ip = {ip_address} aborted connection")
        except AbortError as e:
            logger.warning(
                f"Agent with ip = {ip_address} "
                f"Don't have granted access, aborting RPC AddSettingsSubscribe"
            )
            raise e
        except Exception as e:
            context.set_code(StatusCode.INTERNAL)
            logger.error(f"Error during RPC AddSettingsSubscribe:\n{traceback.format_exc()}")
        finally:
            self.__handle_connection_closed(ip_address)

    async def NotifyDirectoryStatus(self, request: pb.DirectoryStatus, context: ServicerContext) -> pb.EmptyMessage:
        ip_address = self.__extract_ip(context)
        try:
            token = self.__extract_access_token(context)
            if not self.__validate_auth(token, ip_address, "notifying directory status"):
                await context.abort(StatusCode.UNAUTHENTICATED)

            await DirectoryQueries.change_directory_status(request.id, request.is_missing)

            return pb.EmptyMessage()
        except AioRpcError:
            logger.warning(f"Agent with ip = {ip_address} aborted connection")
        except AbortError as e:
            logger.warning(
                f"Agent with ip = {ip_address} "
                f"Don't have granted access, aborting RPC NotifyDirectoryStatus"
            )
            self.__handle_connection_closed(ip_address)
            raise e
        except Exception as e:
            context.set_code(StatusCode.INTERNAL)
            logger.error(f"Error during RPC NotifyDirectoryStatus:\n{traceback.format_exc()}")
            self.__handle_connection_closed(ip_address)

    async def SendFileDump(self, request: pb.FileDump, context: ServicerContext) -> pb.EmptyMessage:
        ip_address = self.__extract_ip(context)
        try:
            token = self.__extract_access_token(context)
            if not self.__validate_auth(token, ip_address, "sending file dump"):
                await context.abort(StatusCode.UNAUTHENTICATED)

            file_data = FileDumpDTO.model_validate(request, from_attributes=True)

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
                        line_number=kw_s_result.line_number + file_data.begin_line_number,
                    )
                    event = await EventQueries.add_event(event_add)
                    if event is None:
                        context.abort(
                            StatusCode.INVALID_ARGUMENT,
                            details=f"Directory with id {settings.directory_id} does not exist"
                        )

                    user = await get_user_by_id(settings.user_id)
                    if user is not None:
                        rabbitmq_publisher = RabbitMQPublisher()
                        await rabbitmq_publisher.publish_message_to_send(
                            MessageDTO(
                                email=user.email,
                                title=f"Found keyword in {settings.directory.path}",
                                body=f"Keyword {event.keyword} was found in file {settings.directory.path}/{event.filename}at line {event.line_number}:\n"
                                     f"{event.line}",
                            )
                        )
                    else:
                        logger.warning("Cannot get email from sso service, skipping email message send")

            return pb.EmptyMessage()
        except AioRpcError:
            logger.warning(f"Agent with ip = {ip_address} aborted connection")
        except AbortError as e:
            logger.warning(
                f"Agent with ip = {ip_address} "
                f"Don't have granted access, aborting RPC NotifyDirectoryStatus"
            )
            self.__handle_connection_closed(ip_address)
            raise e
        except Exception as e:
            context.set_code(StatusCode.INTERNAL)
            logger.error(f"Error during RPC SendFileDump:\n{traceback.format_exc()}")
            self.__handle_connection_closed(ip_address)
