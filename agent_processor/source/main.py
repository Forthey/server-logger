import asyncio
import logging
import os
import time
import threading
import traceback

from models.rabbitmq_publisher import RabbitMQPublisher
from servers.grpc_agents import GRPCAgentsServer
from logger import logger
from servers.rabbit_mq import RabbitMQConsumer

logging.basicConfig(level=logging.INFO)


class AsyncServerThread:
    def __init__(self):
        self.grpc_agents_server = GRPCAgentsServer()
        self.rabbitmq_consumer = None
        self.loop = None
        self.server_thread = None
        self.shutdown_event = threading.Event()

    async def __serve(self):
        rabbitmq_publisher = RabbitMQPublisher()

        await asyncio.gather(
            self.grpc_agents_server.serve(),
            self.rabbitmq_consumer.consume(),
            rabbitmq_publisher.run_connect(),
        )

        await self.__wait_for_shutdown()

        logger.info("Agents server is stopping...")
        await self.grpc_agents_server.stop(3)
        logger.info("Agents server stopped gracefully")

    async def __wait_for_shutdown(self):
        while not self.shutdown_event.is_set():
            await asyncio.sleep(0.5)

    def __run_server(self):
        self.loop = asyncio.new_event_loop()
        asyncio.set_event_loop(self.loop)

        self.rabbitmq_consumer = RabbitMQConsumer(self.loop)

        while True:
            try:
                self.loop.run_until_complete(self.__serve())
            except Exception as e:
                logger.error(f"Server error: {traceback.format_exc()}")

    def start(self):
        self.server_thread = threading.Thread(target=self.__run_server, daemon=False)
        self.server_thread.start()

    def stop(self):
        self.shutdown_event.set()
        self.server_thread.join(timeout=10)
        if self.server_thread.is_alive():
            logger.warning("Server thread did not exit gracefully")


def main():
    server = AsyncServerThread()
    server.start()
    logger.info("Server started in background thread")

    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Received KeyboardInterrupt, shutting down...")
        server.stop()
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        server.stop()
    finally:
        logger.info("Application exited")


if __name__ == "__main__":
    main()
