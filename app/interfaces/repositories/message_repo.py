"""Abstract repository port for Message / Chat."""
from abc import ABC, abstractmethod
from typing import List, Optional

from app.domain.entities.message import ChatEntity, MessageEntity


class IMessageRepository(ABC):

    @abstractmethod
    async def create_chat(
        self,
        chat_type: str,
        member_ids: List[int],
    ) -> ChatEntity: ...

    @abstractmethod
    async def get_chat(self, chat_id: int) -> Optional[ChatEntity]: ...

    @abstractmethod
    async def get_user_chats(
        self,
        user_id: int,
        limit: int = 20,
        offset: int = 0,
    ) -> List[ChatEntity]: ...

    @abstractmethod
    async def send_message(
        self,
        chat_id: int,
        sender_id: int,
        content: str,
        message_type: str = "text",
        reply_to_id: Optional[int] = None,
    ) -> MessageEntity: ...

    @abstractmethod
    async def get_history(
        self,
        chat_id: int,
        limit: int = 50,
        offset: int = 0,
    ) -> List[MessageEntity]: ...

    @abstractmethod
    async def delete_message(self, message_id: int, user_id: int) -> None: ...
