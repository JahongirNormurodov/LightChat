"""Pure domain entities — Chat and Message."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class ChatEntity:
    id: int
    chat_type: str        # "private" | "group"
    created_at: datetime = field(default_factory=datetime.utcnow)


@dataclass
class MessageEntity:
    id: int
    chat_id: int
    sender_id: Optional[int]
    content: Optional[str]
    message_type: str = "text"
    reply_to_id: Optional[int] = None
    is_deleted: bool = False
    is_edited: bool = False
    created_at: datetime = field(default_factory=datetime.utcnow)
    updated_at: datetime = field(default_factory=datetime.utcnow)
