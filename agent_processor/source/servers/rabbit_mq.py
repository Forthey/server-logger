import asyncio
import logging
import sys
from asyncio import AbstractEventLoop

from aio_pika import connect, AMQPException
from aiormq import AMQPConnectionError
from pydantic import ValidationError

from config import settings
from logger import logger
from queue_manager import QueueManager
from schemas import Directory
from schemas.settings import SettingsChangeInfo

aio_pika_logger = logging.getLogger("aio_pika")
aio_pika_logger.propagate = True
aio_pika_logger.setLevel(logging.INFO)


class RabbitMQConsumer:
    def __init__(self, loop: AbstractEventLoop):
        self.loop = loop
        self.connection = None
        self.channel = None
        self.queue_manager = QueueManager()

    async def __consume_directories_changes(self, args: dict[str, any]):
        queue = await self.channel.declare_queue(
            name="directories_changes",
            durable=True,
            arguments=args
        )

        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                async with message.process(requeue=False):
                    try:
                        directory = Directory.model_validate_json(message.body)
                        await self.queue_manager.publish(f"settings_changes_server_{directory.server_id}",
                                                         SettingsChangeInfo(server_id=directory.server_id))
                    except ValidationError:
                        logger.error(f"Received invalid message while reading directories: {message.body}")

    async def __consume_settings_changes(self, args: dict[str, any]):
        queue = await self.channel.declare_queue(
            name="settings_changes",
            durable=True,
            arguments=args
        )

        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                async with message.process(requeue=False):
                    try:
                        settings_change_info = SettingsChangeInfo.model_validate_json(message.body)
                        await self.queue_manager.publish(f"settings_changes_server_{settings_change_info.server_id}",
                                                         settings_change_info)
                    except ValidationError:
                        logger.error(f"Received invalid message while reading settings: {message.body}")

    async def consume(self):
        while True:
            try:
                logger.info("Connecting to RabbitMQ...")

                self.connection = await connect(
                    settings.rabbitmq_url,
                    timeout=5
                )

                args = {
                    "x-dead-letter-exchange": "dlx",
                    "x-message-ttl": 60000,  # `60 секунд`
                }

                self.channel = await self.connection.channel()

                await self.channel.set_qos(prefetch_count=1)

                logger.info("Connected to RabbitMQ, listening changes queues...")
                await asyncio.gather(
                    self.__consume_directories_changes(args),
                    self.__consume_settings_changes(args),
                )
            except (TimeoutError, AMQPException):
                logger.warning("Could not connect to RabbitMQ, retrying in 5 seconds...")
                await asyncio.sleep(5)
