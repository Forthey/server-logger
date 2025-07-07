import asyncio
from typing import List

from aio_pika import connect, Message, DeliveryMode, ExchangeType, AMQPException
from aio_pika.abc import AbstractRobustConnection, AbstractRobustQueue, AbstractRobustExchange, AbstractRobustChannel

from config import settings
from logger import logger
from patterns import singleton
from schemas.rabbitmq import SettingsChangeInfo, DirectoryChangeInfo


@singleton
class RabbitMQPublisher:
    def __init__(self):
        self.__connection: AbstractRobustConnection | None = None
        self.__channel: AbstractRobustChannel | None = None
        self.__queued_messages: List[(str, Message)] = []
        self.__exchange: AbstractRobustExchange | None = None
        self.__queues: dict[str, AbstractRobustQueue] = {}

    async def __publish_queued_messages(self):
        try:
            for queue_name, message in self.__queued_messages:
                await self.__exchange.publish(
                    message=message,
                    routing_key=queue_name,
                )
        except AMQPException:
            self.__connection = None

    async def run_connect(self):
        while True:
            await asyncio.sleep(5)
            try:
                if self.__connection is not None and not self.__connection.is_closed:
                    await self.__publish_queued_messages()
                    continue

                logger.info("Connecting to RabbitMQ...")

                self.__connection = await connect(settings.rabbitmq_url)
                self.__channel = await self.__connection.channel(publisher_confirms=True)
                self.__exchange = await self.__channel.declare_exchange(
                    name="multi_queue_exchange",
                    type=ExchangeType.DIRECT,
                    durable=True
                )
                args = {
                    "x-dead-letter-exchange": "dlx",
                    "x-message-ttl": 60000,  # 60 секунд
                }
                queue_directories = await self.__channel.declare_queue(
                    name="directories_changes",
                    durable=True,
                    arguments=args
                )
                queue_settings = await self.__channel.declare_queue(
                    name="settings_changes",
                    durable=True,
                    arguments=args
                )
                await queue_directories.bind(self.__exchange, routing_key="directories_changes")
                await queue_settings.bind(self.__exchange, routing_key="settings_changes")

                logger.info("Connected to RabbitMQ and ready to publish")
            except AMQPException:
                logger.warning("Could not connect to RabbitMQ, retrying in 5 seconds...")
                self.__connection = None

    async def publish(self, key: str, data: str):
        message = Message(
            body=data.encode(),
            delivery_mode=DeliveryMode.PERSISTENT
        )

        if self.__connection is None:
            self.__queued_messages.append((key, message))
            return

        try:
            await self.__exchange.publish(message, routing_key=key)
        except AMQPException:
            self.__connection = None

    async def publish_settings_changes(self, settings_info: SettingsChangeInfo):
        await self.publish("settings_changes", settings_info.model_dump_json())

    async def publish_directories_changes(self, directory_info: DirectoryChangeInfo):
        await self.publish("directories_changes", directory_info.model_dump_json())
