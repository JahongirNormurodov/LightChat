"""Messages and WebSocket router endpoints."""
from typing import List

from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect, status

from api.v1.dependencies.auth_dep import get_current_user
from api.v1.dependencies.pagination import Pagination
from api.v1.schemas.message_schema import MessageOut, SendMessageRequest
from app.domain.entities.user import UserEntity
from app.use_cases.chat.get_history import GetHistoryUseCase
from app.use_cases.chat.send_message import SendMessageUseCase
from core.container import get_get_history_uc, get_send_message_uc, jwt_service
from infrastructure.websocket.manager import manager

router = APIRouter(tags=["messages"])


@router.post("/chats/{chat_id}/messages", response_model=MessageOut, status_code=status.HTTP_201_CREATED)
async def send_message(
    chat_id: int,
    data: SendMessageRequest,
    user: UserEntity = Depends(get_current_user),
    uc: SendMessageUseCase = Depends(get_send_message_uc),
):
    msg = await uc.execute(
        chat_id=chat_id,
        sender_id=user.id,
        content=data.content,
        message_type=data.message_type,
        reply_to_id=data.reply_to_id,
    )

    # Broadcast to websocket
    await manager.broadcast(
        chat_id,
        {
            "event": "new_message",
            "data": {
                "id": msg.id,
                "chat_id": msg.chat_id,
                "sender_id": msg.sender_id,
                "content": msg.content,
            },
        },
    )
    return msg


@router.get("/chats/{chat_id}/messages", response_model=List[MessageOut])
async def get_messages(
    chat_id: int,
    user: UserEntity = Depends(get_current_user),
    pg: Pagination = Depends(),
    uc: GetHistoryUseCase = Depends(get_get_history_uc),
):
    return await uc.execute(chat_id, limit=pg.limit, offset=pg.offset)


@router.websocket("/ws/{chat_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    chat_id: int,
    token: str | None = None,
):
    """WebSocket connection — token query param orqali autentifikatsiya talab qilinadi.

    Ulanish: ws://host/ws/{chat_id}?token=<access_token>
    """
    if not token:
        await websocket.close(code=4001, reason="Token required")
        return

    user_id_str = jwt_service.verify_access_token(token)
    if not user_id_str:
        await websocket.close(code=4003, reason="Invalid or expired token")
        return

    await manager.connect(chat_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(chat_id, websocket)
