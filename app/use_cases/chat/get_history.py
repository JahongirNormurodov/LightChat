"""GetHistoryUseCase — fetches paginated messages for a chat."""
from typing import List

from app.domain.entities.message import MessageEntity
from app.interfaces.repositories.message_repo import IMessageRepository
from app.domain.value_objects.exceptions import ChatNotFoundError


class GetHistoryUseCase:

    def __init__(self, message_repo: IMessageRepository) -> None:
        self._msgs = message_repo

    async def execute(
        self,
        chat_id: int,
        limit: int = 50,
        offset: int = 0,
    ) -> List[MessageEntity]:
        chat = await self._msgs.get_chat(chat_id)
        if not chat:
            raise ChatNotFoundError(chat_id)
        return await self._msgs.get_history(chat_id, limit=limit, offset=offset)
