"""ORM models for User and Profile."""
from datetime import datetime, timezone

from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship

from infrastructure.database.base import Base


class UserModel(Base):
    __tablename__ = "users"

    id               = Column(Integer, primary_key=True, index=True)
    username         = Column(String(50),  nullable=False, unique=True, index=True)
    email            = Column(String(255), nullable=False, unique=True, index=True)
    hashed_password  = Column(String(255), nullable=False)
    is_active        = Column(Boolean, default=True,  nullable=False)
    is_verified      = Column(Boolean, default=False, nullable=False)
    is_superuser     = Column(Boolean, default=False, nullable=False)
    created_at       = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at       = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc),
                              onupdate=lambda: datetime.now(timezone.utc))

    profile          = relationship("ProfileModel", back_populates="user",
                                    uselist=False, cascade="all, delete-orphan")
    refresh_tokens   = relationship("RefreshTokenModel", back_populates="user",
                                    cascade="all, delete-orphan")
    messages_sent    = relationship("MessageModel", back_populates="sender")
    chat_memberships = relationship("MemberModel",  back_populates="user",
                                    cascade="all, delete-orphan")


class ProfileModel(Base):
    __tablename__ = "profiles"

    id         = Column(Integer, primary_key=True, index=True)
    user_id    = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"),
                        nullable=False, unique=True)
    first_name = Column(String(100), nullable=True)
    last_name  = Column(String(100), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    cover_url  = Column(String(500), nullable=True)
    bio        = Column(Text,        nullable=True)
    website    = Column(String(255), nullable=True)
    location   = Column(String(255), nullable=True)
    gender     = Column(String(30),  nullable=True)
    birthday   = Column(DateTime,    nullable=True)
    is_private = Column(Boolean, default=False, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    user = relationship("UserModel", back_populates="profile")
