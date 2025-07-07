import asyncio
from contextlib import asynccontextmanager

import uvicorn
from starlette.middleware.cors import CORSMiddleware
from fastapi import FastAPI

from logger import logger
from new_types import DirectoryStatusEnum
from rabbitmq.rabbitmq_publisher import RabbitMQPublisher
from routers import routers
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting RabbitMQ publisher...")
    rabbitmq_publisher = RabbitMQPublisher()
    task = asyncio.create_task(rabbitmq_publisher.run_connect())
    logger.info("RabbitMQ publisher started")
    yield
    logger.info("Stopping RabbitMQ publisher...")
    task.cancel()
    try:
        await task
    except asyncio.CancelledError:
        logger.info("RabbitMQ publisher stopped")


app = FastAPI(
    title="Main service",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "https://s1mple-log.duckdns.org"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in routers:
    app.include_router(router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=settings.port)
