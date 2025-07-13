import asyncio
import logging

from aio_pika import connect, AMQPException
from pydantic import ValidationError

from config import settings
from logger import logger
from models.message_sender import MessageSender
from schemas import MessageDTO

aio_pika_logger = logging.getLogger("aio_pika")
aio_pika_logger.propagate = True
aio_pika_logger.setLevel(logging.INFO)


class RabbitMQConsumer:
    def __init__(self):
        self.connection = None
        self.channel = None
        self.message_sender = MessageSender(
            settings.api_email, settings.api_password, settings.smtp_url,
            settings.event_message_number, settings.message_timeout_send_time_minutes
        )

    async def __consume_messages(self, args: dict[str, any]):
        queue = await self.channel.declare_queue(
            name="email_messages",
            durable=True,
            arguments=args
        )

        async with queue.iterator() as queue_iter:
            async for message in queue_iter:
                async with message.process(requeue=False):
                    try:
                        message = MessageDTO.model_validate_json(message.body)
                        await self.message_sender.store_message_to_send(message)
                    except ValidationError:
                        logger.error(f"Received invalid message while reading email messages: {message.body}")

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

                logger.info("Connected to RabbitMQ, listening queue...")
                await self.__consume_messages(args)
            except AMQPException:
                logger.warning("Could not connect to RabbitMQ, retrying in 5 seconds...")
                await asyncio.sleep(5)
