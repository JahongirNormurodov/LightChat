"""Chats router endpoints."""
from typing import List

from fastapi import APIRouter, Depends, status

from api.v1.dependencies.auth_dep import get_current_user
from api.v1.dependencies.pagination import Pagination
from api.v1.schemas.message_schema import ChatOut, CreateChatRequest
from app.domain.entities.user import UserEntity
from core.container import get_message_repo
from infrastructure.database.repositories.message_repo_impl import MessageRepositoryImpl

router = APIRouter(prefix="/chats", tags=["chats"])


@router.post("", response_model=ChatOut, status_code=status.HTTP_201_CREATED)
async def create_chat(
    data: CreateChatRequest,
    user: UserEntity = Depends(get_current_user),
    repo: MessageRepositoryImpl = Depends(get_message_repo),
):
    members = list(set(data.member_ids + [user.id]))
    return await repo.create_chat(chat_type=data.chat_type, member_ids=members)


@router.get("", response_model=List[ChatOut])
async def list_chats(
    user: UserEntity = Depends(get_current_user),
    repo: MessageRepositoryImpl = Depends(get_message_repo),
    pg: Pagination = Depends(),
):
    return await repo.get_user_chats(user.id, limit=pg.limit, offset=pg.offset)
