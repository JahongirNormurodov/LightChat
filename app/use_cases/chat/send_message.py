"""SendMessageUseCase — sends a message in a chat."""
from app.domain.entities.message import MessageEntity
from app.interfaces.repositories.message_repo import IMessageRepository
from app.domain.value_objects.exceptions import ChatNotFoundError


class SendMessageUseCase:

    def __init__(self, message_repo: IMessageRepository) -> None:
        self._msgs = message_repo

    async def execute(
        self,
        chat_id: int,
        sender_id: int,
        content: str,
        message_type: str = "text",
        reply_to_id: int | None = None,
    ) -> MessageEntity:
        chat = await self._msgs.get_chat(chat_id)
        if not chat:
            raise ChatNotFoundError(chat_id)

        return await self._msgs.send_message(
            chat_id=chat_id,
            sender_id=sender_id,
            content=content,
            message_type=message_type,
            reply_to_id=reply_to_id,
        )
