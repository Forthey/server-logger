import asyncio
from typing import Dict


class QueueManager:
    _instance = None
    queues: Dict[str, asyncio.Queue] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls.queues = {}
        return cls._instance

    @classmethod
    def get_queue(cls, name: str) -> asyncio.Queue:
        if name not in cls.queues:
            cls.queues[name] = asyncio.Queue()
        return cls.queues[name]

    @classmethod
    async def publish(cls, queue_name: str, message):
        queue = cls.get_queue(queue_name)
        await queue.put(message)

    @classmethod
    async def subscribe(cls, queue_name: str, timeout: float | None = None):
        queue = cls.get_queue(queue_name)
        try:
            return await asyncio.wait_for(queue.get(), timeout=timeout)
        except asyncio.TimeoutError:
            return None
