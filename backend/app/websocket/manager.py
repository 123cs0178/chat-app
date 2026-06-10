from fastapi import WebSocket
from typing import Dict, List
from uuid import UUID
import json


class ConnectionManager:
    """
    Manages all active WebSocket connections across all conversations.

    Structure:
        active_connections = {
            "conversation_id": [WebSocket, WebSocket, ...]
        }

    Each conversation is a "room". When a message arrives,
    it's broadcast to all sockets in that room.
    
    This is an in-memory implementation — suitable for a single
    server instance. At scale, you'd replace the in-memory dict
    with Redis Pub/Sub so multiple server instances share state.
    """

    def __init__(self):
        # Maps conversation_id (str) → list of active WebSocket connections
        self.active_connections: Dict[str, List[WebSocket]] = {}

        # Maps user_id (str) → set of conversation_ids they're connected to
        # Used for presence tracking — "is this user online anywhere?"
        self.user_connections: Dict[str, set] = {}

    async def connect(
        self,
        websocket: WebSocket,
        conversation_id: str,
        user_id: str
    ):
        """
        Accept the WebSocket connection and register it in both maps.
        Called once when a client first connects.
        """
        await websocket.accept()

        # Add to conversation room
        if conversation_id not in self.active_connections:
            self.active_connections[conversation_id] = []
        self.active_connections[conversation_id].append(websocket)

        # Track which conversations this user is in
        if user_id not in self.user_connections:
            self.user_connections[user_id] = set()
        self.user_connections[user_id].add(conversation_id)

    def disconnect(
        self,
        websocket: WebSocket,
        conversation_id: str,
        user_id: str
    ):
        """
        Remove the connection from both maps.
        Called when the client disconnects (browser closes,
        network drops, user navigates away).
        """
        # Remove from conversation room
        if conversation_id in self.active_connections:
            connections = self.active_connections[conversation_id]
            if websocket in connections:
                connections.remove(websocket)
            # Clean up empty rooms
            if not connections:
                del self.active_connections[conversation_id]

        # Remove conversation from user's active set
        if user_id in self.user_connections:
            self.user_connections[user_id].discard(conversation_id)
            # Clean up if user has no active connections anywhere
            if not self.user_connections[user_id]:
                del self.user_connections[user_id]

    def is_user_online(self, user_id: str) -> bool:
        """
        Returns True if the user has at least one active
        WebSocket connection anywhere in the app.
        """
        return (
            user_id in self.user_connections
            and len(self.user_connections[user_id]) > 0
        )

    async def broadcast_to_conversation(
        self,
        conversation_id: str,
        message: dict,
        exclude_websocket: WebSocket = None
    ):
        """
        Send a JSON event to everyone connected to a conversation room.

        exclude_websocket: optionally skip the sender's own socket.
        Used for events like typing indicators where the sender
        doesn't need to receive their own event back.
        """
        connections = self.active_connections.get(conversation_id, [])

        # Iterate over a copy — connections may drop mid-broadcast
        for connection in connections.copy():
            if connection is exclude_websocket:
                continue
            try:
                await connection.send_json(message)
            except Exception:
                # Connection is dead — remove it silently
                connections.remove(connection)

    async def send_to_user(self, user_id: str, message: dict):
        """
        Send an event to all connections belonging to a specific user,
        across all conversations they're connected to.

        Used for presence events — when User A comes online,
        notify User B regardless of which conversation room B is in.
        """
        user_convos = self.user_connections.get(user_id, set())

        for conversation_id in user_convos.copy():
            connections = self.active_connections.get(conversation_id, [])
            for connection in connections.copy():
                try:
                    await connection.send_json(message)
                except Exception:
                    connections.remove(connection)


# Singleton — one manager instance shared across the entire app
manager = ConnectionManager()
