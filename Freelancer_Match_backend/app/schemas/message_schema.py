"""
Schemas for messages and chat rooms
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ============ Chat Room Schemas ============

class ChatRoomCreate(BaseModel):
    """Create a new chat room"""
    project_id: Optional[str] = None
    contract_id: Optional[str] = None
    name: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None

    class Config:
        from_attributes = True


class ChatRoomUpdate(BaseModel):
    """Update chat room details"""
    name: Optional[str] = None
    description: Optional[str] = None

    class Config:
        from_attributes = True


class ChatRoomOut(BaseModel):
    """Chat room response"""
    id: str
    project_id: Optional[str]
    contract_id: Optional[str]
    name: str
    description: Optional[str]
    created_at: datetime
    updated_at: datetime
    participants_count: int = 0

    class Config:
        from_attributes = True


# ============ Message Schemas ============

class MessageCreate(BaseModel):
    """Create a new message"""
    content: str = Field(..., min_length=1, max_length=5000)
    message_type: str = "text"
    file_url: Optional[str] = None

    class Config:
        from_attributes = True


class MessageOut(BaseModel):
    """Message response"""
    id: str
    chat_room_id: str
    sender_id: str
    sender_name: Optional[str] = None
    sender_email: Optional[str] = None
    content: str
    message_type: str
    file_url: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ChatRoomWithMessages(BaseModel):
    """Chat room with message history"""
    id: str
    project_id: Optional[str]
    contract_id: Optional[str]
    name: str
    description: Optional[str]
    created_at: datetime
    messages: List[MessageOut] = []

    class Config:
        from_attributes = True


# ============ Notification Schemas ============

class NotificationCreate(BaseModel):
    """Create a notification"""
    user_id: str
    title: str = Field(..., min_length=1, max_length=255)
    content: str = Field(..., min_length=1)
    notification_type: str
    link_url: Optional[str] = None

    class Config:
        from_attributes = True


class NotificationUpdate(BaseModel):
    """Update notification status"""
    is_read: Optional[bool] = None

    class Config:
        from_attributes = True


class NotificationOut(BaseModel):
    """Notification response"""
    id: str
    user_id: str
    title: str
    content: str
    notification_type: str
    link_url: Optional[str]
    is_read: bool
    created_at: datetime
    read_at: Optional[datetime]

    class Config:
        from_attributes = True


class NotificationListOut(BaseModel):
    """Notification list response"""
    notifications: List[NotificationOut]
    total: int
    unread_count: int

    class Config:
        from_attributes = True


# ============ WebSocket Message Schemas ============

class WSMessageData(BaseModel):
    """WebSocket message payload"""
    action: str  # send_message, user_joined, user_left, typing
    content: Optional[str] = None
    message_type: str = "text"
    file_url: Optional[str] = None

    class Config:
        from_attributes = True


class WSMessageResponse(BaseModel):
    """WebSocket message response"""
    action: str
    user_id: str
    user_email: str
    user_name: Optional[str]
    content: Optional[str]
    message_id: Optional[str]
    timestamp: datetime
    message_type: str = "text"
    file_url: Optional[str]

    class Config:
        from_attributes = True
