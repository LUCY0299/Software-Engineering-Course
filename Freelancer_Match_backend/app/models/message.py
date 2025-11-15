"""
Message and ChatRoom models for real-time communication
"""

from sqlalchemy import Column, String, Text, DateTime, ForeignKey, Integer, Enum as SQLEnum, Boolean
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
from enum import Enum

from app.core.database import Base


class MessageType(str, Enum):
    """Message type enumeration"""
    TEXT = "text"
    SYSTEM = "system"
    FILE = "file"


class ChatRoom(Base):
    """Chat room model"""
    __tablename__ = "chat_rooms"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    project_id = Column(CHAR(36), ForeignKey("projects.project_id", ondelete="CASCADE"), nullable=True)
    contract_id = Column(CHAR(36), ForeignKey("contracts.contract_id", ondelete="CASCADE"), nullable=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    project = relationship("Project", backref="chat_rooms")
    contract = relationship("Contract", backref="chat_rooms")
    messages = relationship("Message", cascade="all, delete-orphan", backref="chat_room")
    participants = relationship("ChatRoomParticipant", cascade="all, delete-orphan", backref="chat_room")

    def __repr__(self):
        return f"<ChatRoom {self.id}>"


class ChatRoomParticipant(Base):
    """Chat room participants association"""
    __tablename__ = "chat_room_participants"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    chat_room_id = Column(CHAR(36), ForeignKey("chat_rooms.id", ondelete="CASCADE"), nullable=False)
    user_id = Column(CHAR(36), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    joined_at = Column(DateTime, default=datetime.utcnow)
    last_read_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", backref="chat_rooms")

    def __repr__(self):
        return f"<Participant {self.user_id} in {self.chat_room_id}>"


class Message(Base):
    """Message model for storing chat messages"""
    __tablename__ = "messages"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    chat_room_id = Column(CHAR(36), ForeignKey("chat_rooms.id", ondelete="CASCADE"), nullable=False)
    sender_id = Column(CHAR(36), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)
    message_type = Column(SQLEnum(MessageType), default=MessageType.TEXT)
    file_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    sender = relationship("User", backref="messages")

    def __repr__(self):
        return f"<Message {self.id}>"


class Notification(Base):
    """Notification model for system events"""
    __tablename__ = "notifications"

    id = Column(CHAR(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = Column(CHAR(36), ForeignKey("users.user_id", ondelete="CASCADE"), nullable=False)
    title = Column(String(255), nullable=False)
    content = Column(Text, nullable=False)
    notification_type = Column(String(50), nullable=False)  # new_message, proposal_accepted, etc.
    link_url = Column(String(500), nullable=True)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    read_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship("User", backref="notifications")

    def __repr__(self):
        return f"<Notification {self.id}>"