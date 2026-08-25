"""Message and Chat request/response schemas."""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, ConfigDict, Field


class ChatOut(BaseModel):
    id: int
    chat_type: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MessageOut(BaseModel):
    id: int
    chat_id: int
    sender_id: Optional[int] = None
    content: Optional[str] = None
    message_type: str = "text"
    reply_to_id: Optional[int] = None
    is_deleted: bool = False
    is_edited: bool = False
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SendMessageRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=4000)
    message_type: str = Field(default="text", max_length=50)
    reply_to_id: Optional[int] = None


class CreateChatRequest(BaseModel):
    chat_type: str = Field(default="private", pattern="^(private|group)$")
    member_ids: List[int] = Field(..., min_length=1)
