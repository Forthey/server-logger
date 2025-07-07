import asyncio
from typing import Dict

from patterns import singleton


@singleton
class QueueManager:
    def __init__(self):
        self.queues: Dict[str, asyncio.Queue] = {}

    def get_queue(self, name: str) -> asyncio.Queue:
        if name not in self.queues:
            self.queues[name] = asyncio.Queue()
        return self.queues[name]

    async def publish(self, queue_name: str, message):
        queue = self.get_queue(queue_name)
        await queue.put(message)

    async def subscribe(self, queue_name: str, timeout: float | None = None):
        queue = self.get_queue(queue_name)
        try:
            return await asyncio.wait_for(queue.get(), timeout=timeout)
        except asyncio.TimeoutError:
            return None
