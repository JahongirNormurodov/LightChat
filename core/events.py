"""Application startup and shutdown events."""
from contextlib import asynccontextmanager

from fastapi import FastAPI
from loguru import logger

from infrastructure.database.connection import engine
from core.container import redis_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    # STARTUP
    try:
        await redis_client.connect()
        logger.info("LightChat started: Redis connected")
    except Exception as e:
        logger.warning(f"Redis unavailable at startup — cache features disabled: {e}")

    yield

    # SHUTDOWN
    try:
        await engine.dispose()
        await redis_client.disconnect()
        logger.info("LightChat stopped: DB & Redis disconnected")
    except Exception as e:
        logger.error(f"Shutdown error: {e}")