"""
Service layer for messages and chat rooms
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, and_
from typing import List, Optional
from datetime import datetime

from app.models import User, Message, ChatRoom, ChatRoomParticipant, Notification
from app.schemas.message_schema import (
    MessageCreate, ChatRoomCreate, NotificationCreate, NotificationUpdate
)


class ChatRoomService:
    """Service for chat room operations"""

    @staticmethod
    async def create_chat_room(
        db: AsyncSession,
        user_id: str,
        room_data: ChatRoomCreate
    ) -> ChatRoom:
        """Create a new chat room and add creator as participant"""
        chat_room = ChatRoom(
            project_id=room_data.project_id,
            contract_id=room_data.contract_id,
            name=room_data.name,
            description=room_data.description
        )
        db.add(chat_room)
        await db.flush()

        # Add creator as participant
        participant = ChatRoomParticipant(
            chat_room_id=chat_room.id,
            user_id=user_id
        )
        db.add(participant)
        await db.commit()
        await db.refresh(chat_room)
        return chat_room

    @staticmethod
    async def get_or_create_project_chat_room(
        db: AsyncSession,
        project_id: str,
        user_id: str
    ) -> ChatRoom:
        """Get or create a chat room for a project"""
        # Check if chat room exists
        result = await db.execute(
            select(ChatRoom).where(
                ChatRoom.project_id == project_id
            )
        )
        chat_room = result.scalars().first()

        if not chat_room:
            # Create new chat room
            result = await db.execute(
                select(User).where(User.user_id == user_id)
            )
            user = result.scalars().first()
            
            chat_room = ChatRoom(
                project_id=project_id,
                name=f"Project Chat - {project_id[:8]}"
            )
            db.add(chat_room)
            await db.flush()

        # Add user as participant if not already
        result = await db.execute(
            select(ChatRoomParticipant).where(
                and_(
                    ChatRoomParticipant.chat_room_id == chat_room.id,
                    ChatRoomParticipant.user_id == user_id
                )
            )
        )
        participant = result.scalars().first()

        if not participant:
            participant = ChatRoomParticipant(
                chat_room_id=chat_room.id,
                user_id=user_id
            )
            db.add(participant)

        await db.commit()
        await db.refresh(chat_room)
        return chat_room

    @staticmethod
    async def get_or_create_contract_chat_room(
        db: AsyncSession,
        contract_id: str,
        user_id: str
    ) -> ChatRoom:
        """Get or create a chat room for a contract"""
        result = await db.execute(
            select(ChatRoom).where(
                ChatRoom.contract_id == contract_id
            )
        )
        chat_room = result.scalars().first()

        if not chat_room:
            chat_room = ChatRoom(
                contract_id=contract_id,
                name=f"Contract Chat - {contract_id[:8]}"
            )
            db.add(chat_room)
            await db.flush()

        # Add user as participant if not already
        result = await db.execute(
            select(ChatRoomParticipant).where(
                and_(
                    ChatRoomParticipant.chat_room_id == chat_room.id,
                    ChatRoomParticipant.user_id == user_id
                )
            )
        )
        participant = result.scalars().first()

        if not participant:
            participant = ChatRoomParticipant(
                chat_room_id=chat_room.id,
                user_id=user_id
            )
            db.add(participant)

        await db.commit()
        await db.refresh(chat_room)
        return chat_room

    @staticmethod
    async def get_user_chat_rooms(
        db: AsyncSession,
        user_id: str,
        skip: int = 0,
        limit: int = 50
    ) -> List[ChatRoom]:
        """Get all chat rooms for a user"""
        result = await db.execute(
            select(ChatRoom).join(ChatRoomParticipant).where(
                ChatRoomParticipant.user_id == user_id
            ).offset(skip).limit(limit)
        )
        return result.scalars().all()

    @staticmethod
    async def get_chat_room(
        db: AsyncSession,
        room_id: str,
        user_id: str
    ) -> Optional[ChatRoom]:
        """Get a specific chat room (verify user is participant)"""
        result = await db.execute(
            select(ChatRoom).where(ChatRoom.id == room_id)
        )
        chat_room = result.scalars().first()

        if not chat_room:
            return None

        # Verify user is a participant
        result = await db.execute(
            select(ChatRoomParticipant).where(
                and_(
                    ChatRoomParticipant.chat_room_id == room_id,
                    ChatRoomParticipant.user_id == user_id
                )
            )
        )
        participant = result.scalars().first()

        if not participant:
            return None

        return chat_room

    @staticmethod
    async def add_participant(
        db: AsyncSession,
        room_id: str,
        user_id: str
    ) -> ChatRoomParticipant:
        """Add user to chat room"""
        # Check if already participant
        result = await db.execute(
            select(ChatRoomParticipant).where(
                and_(
                    ChatRoomParticipant.chat_room_id == room_id,
                    ChatRoomParticipant.user_id == user_id
                )
            )
        )
        participant = result.scalars().first()

        if participant:
            return participant

        participant = ChatRoomParticipant(
            chat_room_id=room_id,
            user_id=user_id
        )
        db.add(participant)
        await db.commit()
        await db.refresh(participant)
        return participant


class MessageService:
    """Service for message operations"""

    @staticmethod
    async def create_message(
        db: AsyncSession,
        room_id: str,
        sender_id: str,
        message_data: MessageCreate
    ) -> Message:
        """Create a new message"""
        message = Message(
            chat_room_id=room_id,
            sender_id=sender_id,
            content=message_data.content,
            message_type=message_data.message_type,
            file_url=message_data.file_url
        )
        db.add(message)
        await db.commit()
        await db.refresh(message)
        return message

    @staticmethod
    async def get_chat_messages(
        db: AsyncSession,
        room_id: str,
        skip: int = 0,
        limit: int = 50
    ) -> List[Message]:
        """Get messages for a chat room"""
        result = await db.execute(
            select(Message).where(
                Message.chat_room_id == room_id
            ).order_by(desc(Message.created_at)).offset(skip).limit(limit)
        )
        messages = result.scalars().all()
        # Reverse to show chronological order
        return list(reversed(messages))

    @staticmethod
    async def get_message(
        db: AsyncSession,
        message_id: str
    ) -> Optional[Message]:
        """Get a specific message"""
        result = await db.execute(
            select(Message).where(Message.id == message_id)
        )
        return result.scalars().first()


class NotificationService:
    """Service for notification operations"""

    @staticmethod
    async def create_notification(
        db: AsyncSession,
        notification_data: NotificationCreate
    ) -> Notification:
        """Create a new notification"""
        notification = Notification(
            user_id=notification_data.user_id,
            title=notification_data.title,
            content=notification_data.content,
            notification_type=notification_data.notification_type,
            link_url=notification_data.link_url
        )
        db.add(notification)
        await db.commit()
        await db.refresh(notification)
        return notification

    @staticmethod
    async def get_user_notifications(
        db: AsyncSession,
        user_id: str,
        skip: int = 0,
        limit: int = 50,
        include_read: bool = True
    ) -> tuple[List[Notification], int]:
        """Get notifications for a user"""
        query = select(Notification).where(
            Notification.user_id == user_id
        )

        if not include_read:
            query = query.where(Notification.is_read == False)

        # Get total count
        result = await db.execute(select(Notification).where(Notification.user_id == user_id))
        total_count = len(result.scalars().all())

        # Get paginated results
        result = await db.execute(
            query.order_by(desc(Notification.created_at)).offset(skip).limit(limit)
        )
        notifications = result.scalars().all()
        return notifications, total_count

    @staticmethod
    async def get_unread_count(
        db: AsyncSession,
        user_id: str
    ) -> int:
        """Get count of unread notifications"""
        result = await db.execute(
            select(Notification).where(
                and_(
                    Notification.user_id == user_id,
                    Notification.is_read == False
                )
            )
        )
        return len(result.scalars().all())

    @staticmethod
    async def mark_as_read(
        db: AsyncSession,
        notification_id: str,
        user_id: str
    ) -> Optional[Notification]:
        """Mark notification as read"""
        result = await db.execute(
            select(Notification).where(
                and_(
                    Notification.id == notification_id,
                    Notification.user_id == user_id
                )
            )
        )
        notification = result.scalars().first()

        if notification:
            notification.is_read = True
            notification.read_at = datetime.utcnow()
            await db.commit()
            await db.refresh(notification)

        return notification

    @staticmethod
    async def mark_all_as_read(
        db: AsyncSession,
        user_id: str
    ) -> int:
        """Mark all notifications as read"""
        result = await db.execute(
            select(Notification).where(
                and_(
                    Notification.user_id == user_id,
                    Notification.is_read == False
                )
            )
        )
        notifications = result.scalars().all()
        count = len(notifications)

        for notification in notifications:
            notification.is_read = True
            notification.read_at = datetime.utcnow()

        await db.commit()
        return count

    @staticmethod
    async def delete_notification(
        db: AsyncSession,
        notification_id: str,
        user_id: str
    ) -> bool:
        """Delete a notification"""
        result = await db.execute(
            select(Notification).where(
                and_(
                    Notification.id == notification_id,
                    Notification.user_id == user_id
                )
            )
        )
        notification = result.scalars().first()

        if notification:
            await db.delete(notification)
            await db.commit()
            return True

        return False
