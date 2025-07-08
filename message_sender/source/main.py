import asyncio
import time

from logger import logger
from models.rabbitmq_consumer import RabbitMQConsumer

if __name__ == "__main__":
        try:
            consumer = RabbitMQConsumer()
            asyncio.run(consumer.consume())
        except KeyboardInterrupt:
            logger.warning("Message sender was stopped")
        except Exception as e:
            logger.error(e)
            time.sleep(5)
