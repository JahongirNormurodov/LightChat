"""WebSocket connection manager — handles broadcast per chat room."""
import asyncio
from collections import defaultdict
from typing import Dict, List

from fastapi import WebSocket
from loguru import logger


class ConnectionManager:

    def __init__(self) -> None:
        # chat_id -> list of active WebSocket connections
        self._rooms: Dict[int, List[WebSocket]] = defaultdict(list)

    async def connect(self, chat_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        self._rooms[chat_id].append(websocket)
        logger.debug(f"WS connected: chat={chat_id}")

    def disconnect(self, chat_id: int, websocket: WebSocket) -> None:
        try:
            self._rooms[chat_id].remove(websocket)
        except ValueError:
            pass
        logger.debug(f"WS disconnected: chat={chat_id}")

    async def broadcast(self, chat_id: int, message: dict) -> None:
        """Send a JSON message to every connected client in the room."""
        dead: List[WebSocket] = []
        for ws in list(self._rooms[chat_id]):
            try:
                await ws.send_json(message)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self.disconnect(chat_id, ws)


# Singleton — import from here everywhere
manager = ConnectionManager()
