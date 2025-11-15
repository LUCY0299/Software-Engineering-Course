"""
Router for message and chat room endpoints
"""

import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
import json
from datetime import datetime

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.websocket_manager import manager
from app.models import User, Message
from app.schemas.message_schema import (
    ChatRoomCreate, MessageCreate, ChatRoomOut, MessageOut,
    NotificationOut, NotificationListOut, NotificationCreate
)
from app.services.message_service import (
    ChatRoomService, MessageService, NotificationService
)

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/messages", tags=["messages"])


# ============ Chat Room Endpoints ============

@router.post("/rooms", response_model=ChatRoomOut)
async def create_chat_room(
    room_data: ChatRoomCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create a new chat room"""
    chat_room = await ChatRoomService.create_chat_room(db, current_user.user_id, room_data)
    return ChatRoomOut(
        id=chat_room.id,
        project_id=chat_room.project_id,
        contract_id=chat_room.contract_id,
        name=chat_room.name,
        description=chat_room.description,
        created_at=chat_room.created_at,
        updated_at=chat_room.updated_at,
        participants_count=len(chat_room.participants) if chat_room.participants else 0
    )


@router.get("/rooms", response_model=list[ChatRoomOut])
async def get_my_chat_rooms(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get all chat rooms for current user"""
    chat_rooms = await ChatRoomService.get_user_chat_rooms(
        db, current_user.user_id, skip, limit
    )
    return [
        ChatRoomOut(
            id=room.id,
            project_id=room.project_id,
            contract_id=room.contract_id,
            name=room.name,
            description=room.description,
            created_at=room.created_at,
            updated_at=room.updated_at,
            participants_count=len(room.participants) if room.participants else 0
        )
        for room in chat_rooms
    ]


@router.get("/rooms/project/{project_id}", response_model=ChatRoomOut)
async def get_or_create_project_chat_room(
    project_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get or create chat room for a project"""
    chat_room = await ChatRoomService.get_or_create_project_chat_room(
        db, project_id, current_user.user_id
    )
    return ChatRoomOut(
        id=chat_room.id,
        project_id=chat_room.project_id,
        contract_id=chat_room.contract_id,
        name=chat_room.name,
        description=chat_room.description,
        created_at=chat_room.created_at,
        updated_at=chat_room.updated_at,
        participants_count=len(chat_room.participants) if chat_room.participants else 0
    )


@router.get("/rooms/contract/{contract_id}", response_model=ChatRoomOut)
async def get_or_create_contract_chat_room(
    contract_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get or create chat room for a contract"""
    chat_room = await ChatRoomService.get_or_create_contract_chat_room(
        db, contract_id, current_user.user_id
    )
    return ChatRoomOut(
        id=chat_room.id,
        project_id=chat_room.project_id,
        contract_id=chat_room.contract_id,
        name=chat_room.name,
        description=chat_room.description,
        created_at=chat_room.created_at,
        updated_at=chat_room.updated_at,
        participants_count=len(chat_room.participants) if chat_room.participants else 0
    )


# ============ Message Endpoints ============

@router.get("/{room_id}/messages", response_model=list[MessageOut])
async def get_messages(
    room_id: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get message history for a chat room"""
    # Verify user has access to this room
    chat_room = await ChatRoomService.get_chat_room(db, room_id, current_user.user_id)
    if not chat_room:
        raise HTTPException(status_code=403, detail="Access denied to this chat room")

    messages = await MessageService.get_chat_messages(db, room_id, skip, limit)
    return [
        MessageOut(
            id=msg.id,
            chat_room_id=msg.chat_room_id,
            sender_id=msg.sender_id,
            sender_name=msg.sender.full_name if msg.sender else None,
            sender_email=msg.sender.email if msg.sender else None,
            content=msg.content,
            message_type=msg.message_type,
            file_url=msg.file_url,
            created_at=msg.created_at,
            updated_at=msg.updated_at
        )
        for msg in messages
    ]


# ============ WebSocket Endpoint ============

@router.websocket("/ws/{room_id}/{user_id}")
async def websocket_endpoint(
    room_id: str,
    user_id: str,
    websocket: WebSocket,
    db: AsyncSession = Depends(get_db)
):
    """WebSocket endpoint for real-time chat"""
    try:
        # Verify user exists
        from sqlalchemy import select
        result = await db.execute(select(User).where(User.user_id == user_id))
        user = result.scalars().first()
        if not user:
            await websocket.close(code=4000, reason="User not found")
            return

        # Verify user has access to this room
        chat_room = await ChatRoomService.get_chat_room(db, room_id, user_id)
        if not chat_room:
            await websocket.close(code=4001, reason="Access denied")
            return

        # Connect user
        await manager.connect(room_id, user_id, websocket)

        # Notify others that user joined
        await manager.broadcast(
            room_id,
            {
                "action": "user_joined",
                "user_id": user_id,
                "user_email": user.email,
                "user_name": user.full_name,
                "timestamp": datetime.utcnow().isoformat(),
                "online_users_count": manager.get_room_count(room_id)
            },
            exclude_user=user_id
        )

        while True:
            data = await websocket.receive_text()
            message_data = json.loads(data)

            if message_data.get("action") == "send_message":
                # Create message in database
                message_create = MessageCreate(
                    content=message_data.get("content", ""),
                    message_type=message_data.get("message_type", "text"),
                    file_url=message_data.get("file_url")
                )
                message = await MessageService.create_message(
                    db, room_id, user_id, message_create
                )

                # Broadcast message to all users in room
                await manager.broadcast(
                    room_id,
                    {
                        "action": "new_message",
                        "message_id": message.id,
                        "user_id": user_id,
                        "user_email": user.email,
                        "user_name": user.full_name,
                        "content": message.content,
                        "message_type": message.message_type,
                        "file_url": message.file_url,
                        "timestamp": message.created_at.isoformat()
                    }
                )

                # Create notification for other participants
                participants = chat_room.participants
                for participant in participants:
                    if participant.user_id != user_id:
                        await NotificationService.create_notification(
                            db,
                            NotificationCreate(
                                user_id=participant.user_id,
                                title="新消息",
                                content=f"{user.email} 在 {chat_room.name} 中發送了新消息",
                                notification_type="new_message",
                                link_url=f"/messages/rooms/{room_id}"
                            )
                        )

            elif message_data.get("action") == "typing":
                # Broadcast typing indicator
                await manager.broadcast(
                    room_id,
                    {
                        "action": "user_typing",
                        "user_id": user_id,
                        "user_email": user.email,
                        "user_name": user.full_name,
                        "timestamp": datetime.utcnow().isoformat()
                    },
                    exclude_user=user_id
                )

    except WebSocketDisconnect:
        manager.disconnect(room_id, user_id)

        # Notify others that user left
        user_count = manager.get_room_count(room_id)
        if user_count > 0:
            await manager.broadcast(
                room_id,
                {
                    "action": "user_left",
                    "user_id": user_id,
                    "timestamp": datetime.utcnow().isoformat(),
                    "online_users_count": user_count
                }
            )

        logger.info(f"WebSocket connection closed for user {user_id} in room {room_id}")

    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(room_id, user_id)
        raise


# ============ Notification Endpoints ============

@router.get("/notifications", response_model=NotificationListOut)
async def get_my_notifications(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    unread_only: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get notifications for current user"""
    notifications, total = await NotificationService.get_user_notifications(
        db, current_user.user_id, skip, limit, include_read=not unread_only
    )
    unread_count = await NotificationService.get_unread_count(db, current_user.user_id)

    return NotificationListOut(
        notifications=[
            NotificationOut(
                id=n.id,
                user_id=n.user_id,
                title=n.title,
                content=n.content,
                notification_type=n.notification_type,
                link_url=n.link_url,
                is_read=n.is_read,
                created_at=n.created_at,
                read_at=n.read_at
            )
            for n in notifications
        ],
        total=total,
        unread_count=unread_count
    )


@router.patch("/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark notification as read"""
    notification = await NotificationService.mark_as_read(
        db, notification_id, current_user.user_id
    )
    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    return {"status": "success", "message": "Notification marked as read"}


@router.patch("/notifications/read-all")
async def mark_all_notifications_read(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Mark all notifications as read"""
    count = await NotificationService.mark_all_as_read(db, current_user.user_id)
    return {"status": "success", "marked_count": count}


@router.delete("/notifications/{notification_id}")
async def delete_notification(
    notification_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Delete a notification"""
    success = await NotificationService.delete_notification(
        db, notification_id, current_user.user_id
    )
    if not success:
        raise HTTPException(status_code=404, detail="Notification not found")

    return {"status": "success", "message": "Notification deleted"}
