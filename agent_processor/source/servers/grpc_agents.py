from grpc import aio

from config import settings
from agents_servicer import AgentsProcessor
from database.queries import ServerQueries
from logger import logger

import grpc_files.agents_pb2_grpc as agents_grpc


class GRPCAgentsServer:
    def __init__(self):
        self.server = None

    async def serve(self):
        self.server = aio.server()
        agents_grpc.add_AgentsServicer_to_server(AgentsProcessor(settings.access_secret_key), self.server)
        self.server.add_insecure_port(f"[::]:{settings.port}")

        await ServerQueries.make_all_inactive()
        await self.server.start()
        logger.info(f"Agents Server is running on port {settings.port}")

    async def stop(self, timeout: int | None = None):
        self.server.stop(timeout)
