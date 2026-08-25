from typing import List, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.message import ChatEntity, MessageEntity
from app.interfaces.repositories.message_repo import IMessageRepository
from infrastructure.database.models.message_model import ChatModel, MemberModel, MessageModel


def _to_chat(row: ChatModel) -> ChatEntity:
    return ChatEntity(id=row.id, chat_type=row.chat_type, created_at=row.created_at)


def _to_msg(row: MessageModel) -> MessageEntity:
    return MessageEntity(
        id=row.id,
        chat_id=row.chat_id,
        sender_id=row.sender_id,
        content=row.content,
        message_type=row.message_type,
        reply_to_id=row.reply_to_id,
        is_deleted=row.is_deleted,
        is_edited=row.is_edited,
        created_at=row.created_at,
        updated_at=row.updated_at,
    )


class MessageRepositoryImpl(IMessageRepository):

    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create_chat(
        self,
        chat_type: str,
        member_ids: List[int],
    ) -> ChatEntity:
        chat = ChatModel(chat_type=chat_type)
        self._db.add(chat)
        await self._db.flush()

        for uid in member_ids:
            self._db.add(MemberModel(chat_id=chat.id, user_id=uid))

        await self._db.commit()
        await self._db.refresh(chat)
        return _to_chat(chat)

    async def get_chat(self, chat_id: int) -> Optional[ChatEntity]:
        result = await self._db.execute(
            select(ChatModel).where(ChatModel.id == chat_id)
        )
        row = result.scalar_one_or_none()
        return _to_chat(row) if row else None

    async def get_user_chats(
        self, user_id: int, limit: int = 20, offset: int = 0
    ) -> List[ChatEntity]:
        result = await self._db.execute(
            select(ChatModel)
            .join(MemberModel, MemberModel.chat_id == ChatModel.id)
            .where(MemberModel.user_id == user_id)
            .order_by(ChatModel.id.desc())
            .limit(limit)
            .offset(offset)
        )
        return [_to_chat(row) for row in result.scalars().all()]

    async def send_message(
        self,
        chat_id: int,
        sender_id: int,
        content: str,
        message_type: str = "text",
        reply_to_id: Optional[int] = None,
    ) -> MessageEntity:
        msg = MessageModel(
            chat_id=chat_id,
            sender_id=sender_id,
            content=content,
            message_type=message_type,
            reply_to_id=reply_to_id,
        )
        self._db.add(msg)
        await self._db.commit()
        await self._db.refresh(msg)
        return _to_msg(msg)

    async def get_history(
        self, chat_id: int, limit: int = 50, offset: int = 0
    ) -> List[MessageEntity]:
        result = await self._db.execute(
            select(MessageModel)
            .where(MessageModel.chat_id == chat_id, MessageModel.is_deleted == False)  # noqa: E712
            .order_by(MessageModel.created_at.asc())
            .limit(limit)
            .offset(offset)
        )
        return [_to_msg(row) for row in result.scalars().all()]

    async def delete_message(self, message_id: int, user_id: int) -> None:
        result = await self._db.execute(
            select(MessageModel).where(MessageModel.id == message_id)
        )
        row = result.scalar_one_or_none()
        if row and row.sender_id == user_id:
            row.is_deleted = True
            await self._db.commit()
