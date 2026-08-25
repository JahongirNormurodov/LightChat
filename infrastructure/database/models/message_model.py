"""ORM models for Chat, Member, and Message."""
from datetime import datetime, timezone

from sqlalchemy import (
    Boolean, Column, DateTime, ForeignKey, Integer, String, Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from infrastructure.database.base import Base


class ChatModel(Base):
    __tablename__ = "chats"

    id        = Column(Integer, primary_key=True, index=True)
    chat_type = Column(String(20), default="private", nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    members  = relationship("MemberModel",  back_populates="chat",
                            cascade="all, delete-orphan")
    messages = relationship("MessageModel", back_populates="chat",
                            cascade="all, delete-orphan")


class MemberModel(Base):
    __tablename__ = "members"

    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(Integer, ForeignKey("chats.id", ondelete="CASCADE"),
                        nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),
                        nullable=False)
    role = Column(String(20), default="member", nullable=False)
    custom_name = Column(String(100), nullable=True)
    is_muted    = Column(Boolean, default=False, nullable=False)
    joined_at   = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (UniqueConstraint("chat_id", "user_id", name="uq_chat_member"),)

    chat = relationship("ChatModel",  back_populates="members")
    user = relationship("UserModel",  back_populates="chat_memberships")


class MessageModel(Base):
    __tablename__ = "messages"

    id           = Column(Integer, primary_key=True, index=True)
    chat_id      = Column(Integer, ForeignKey("chats.id",    ondelete="CASCADE"),
                          nullable=False)
    sender_id    = Column(Integer, ForeignKey("users.id",    ondelete="SET NULL"),
                          nullable=True)
    reply_to_id  = Column(Integer, ForeignKey("messages.id", ondelete="SET NULL"),
                          nullable=True)
    message_type = Column(String(50), default="text", nullable=False)
    content      = Column(Text, nullable=True)
    is_deleted   = Column(Boolean, default=False, nullable=False)
    is_edited    = Column(Boolean, default=False, nullable=False)
    created_at   = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at   = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                          onupdate=lambda: datetime.now(timezone.utc))

    chat     = relationship("ChatModel",    back_populates="messages")
    sender   = relationship("UserModel",    back_populates="messages_sent",
                            foreign_keys=[sender_id])
    reply_to = relationship("MessageModel", remote_side="MessageModel.id",
                            back_populates="replies", foreign_keys=[reply_to_id])
    replies  = relationship("MessageModel", back_populates="reply_to",
                            foreign_keys=[reply_to_id])
