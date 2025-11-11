"""
WebSocket connection manager for handling real-time communication
"""

from typing import Dict, Set, List, Optional
import json
from fastapi import WebSocket
import logging

logger = logging.getLogger(__name__)


class ConnectionManager:
    """Manages WebSocket connections for chat rooms"""

    def __init__(self):
        """Initialize connection manager"""
        # room_id -> {user_id -> WebSocket}
        self.active_connections: Dict[str, Dict[str, WebSocket]] = {}
        # user_id -> {room_id -> WebSocket}
        self.user_connections: Dict[str, Dict[str, WebSocket]] = {}

    async def connect(self, room_id: str, user_id: str, websocket: WebSocket):
        """Add a connection to a room"""
        await websocket.accept()

        # Add to active connections by room
        if room_id not in self.active_connections:
            self.active_connections[room_id] = {}
        self.active_connections[room_id][user_id] = websocket

        # Add to user connections
        if user_id not in self.user_connections:
            self.user_connections[user_id] = {}
        self.user_connections[user_id][room_id] = websocket

        logger.info(f"User {user_id} connected to room {room_id}")

    def disconnect(self, room_id: str, user_id: str):
        """Remove a connection from a room"""
        if room_id in self.active_connections:
            if user_id in self.active_connections[room_id]:
                del self.active_connections[room_id][user_id]

                if not self.active_connections[room_id]:
                    del self.active_connections[room_id]

        if user_id in self.user_connections:
            if room_id in self.user_connections[user_id]:
                del self.user_connections[user_id][room_id]

                if not self.user_connections[user_id]:
                    del self.user_connections[user_id]

        logger.info(f"User {user_id} disconnected from room {room_id}")

    async def broadcast(
        self,
        room_id: str,
        message: dict,
        exclude_user: Optional[str] = None
    ):
        """Broadcast message to all users in a room"""
        if room_id not in self.active_connections:
            return

        disconnected_users = []
        for user_id, websocket in self.active_connections[room_id].items():
            if exclude_user and user_id == exclude_user:
                continue

            try:
                await websocket.send_json(message)
            except Exception as e:
                logger.error(f"Error sending message to user {user_id}: {e}")
                disconnected_users.append(user_id)

        # Clean up disconnected users
        for user_id in disconnected_users:
            self.disconnect(room_id, user_id)

    async def send_personal(
        self,
        room_id: str,
        user_id: str,
        message: dict
    ):
        """Send message to a specific user in a room"""
        if room_id in self.active_connections:
            if user_id in self.active_connections[room_id]:
                try:
                    websocket = self.active_connections[room_id][user_id]
                    await websocket.send_json(message)
                except Exception as e:
                    logger.error(f"Error sending personal message to user {user_id}: {e}")
                    self.disconnect(room_id, user_id)

    def get_room_users(self, room_id: str) -> List[str]:
        """Get list of online users in a room"""
        if room_id not in self.active_connections:
            return []
        return list(self.active_connections[room_id].keys())

    def get_room_count(self, room_id: str) -> int:
        """Get count of online users in a room"""
        if room_id not in self.active_connections:
            return 0
        return len(self.active_connections[room_id])

    def is_user_in_room(self, room_id: str, user_id: str) -> bool:
        """Check if user is connected to a room"""
        if room_id not in self.active_connections:
            return False
        return user_id in self.active_connections[room_id]


# Global connection manager instance
manager = ConnectionManager()
