import asyncio
from typing import Dict

from logger import logger
from patterns import singleton


@singleton
class QueueManager:
    def __init__(self):
        self.queues: Dict[str, asyncio.Queue] = {}

    def __get_queue(self, name: str) -> asyncio.Queue | None:
        return self.queues.get(name)

    def create_queue(self, name: str) -> asyncio.Queue:
        if name not in self.queues:
            self.queues[name] = asyncio.Queue()
        return self.queues[name]

    async def publish(self, queue_name: str, message):
        queue = self.__get_queue(queue_name)
        if queue is None:
            logger.warning(f"Trying to publish into non existing queue {queue_name}")
            return
        await queue.put(message)

    async def subscribe(self, queue_name: str, timeout: float | None = None):
        queue = self.__get_queue(queue_name)
        if queue is None:
            logger.warning(f"Trying to subscribe to non existing queue {queue_name}")
            return
        try:
            return await asyncio.wait_for(queue.get(), timeout=timeout)
        except asyncio.TimeoutError:
            return None

    def delete(self, queue_name):
        self.queues.pop(queue_name, None)
