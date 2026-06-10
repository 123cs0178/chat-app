from sqlalchemy.orm import Session
from uuid import UUID
from datetime import timezone
from app.websocket.manager import manager
from app.services.message_service import send_message, mark_message_read
from app.models.user import User


async def handle_message_event(
    data: dict,
    conversation_id: str,
    current_user: User,
    db: Session
):
    """
    Handles incoming "message" events from a client.

    Flow:
    1. Save the message to the database (reusing Module 6's service)
    2. Broadcast the saved message to ALL participants in the room
       (including the sender, so they get the DB-assigned ID/timestamp)
    """
    content = data.get("content", "").strip()
    if not content:
        return

    # Reuse the exact same function from Module 6
    saved_message = send_message(
        conversation_id=UUID(conversation_id),
        sender_id=current_user.id,
        content=content,
        db=db
    )

    # Build the broadcast payload
    broadcast_payload = {
        "type": "message",
        "id": str(saved_message.id),
        "conversation_id": conversation_id,
        "sender_id": str(saved_message.sender_id),
        "content": saved_message.content,
        "is_read": saved_message.is_read,
        "created_at": saved_message.created_at.isoformat(),
        "sender": {
            "id": str(saved_message.sender.id),
            "username": saved_message.sender.username,
            "avatar_url": saved_message.sender.avatar_url,
            "is_online": saved_message.sender.is_online,
        }
    }

    # Broadcast to the entire room including sender
    # Sender needs it back to get the DB-generated ID and timestamp
    await manager.broadcast_to_conversation(conversation_id, broadcast_payload)


async def handle_typing_event(
    event_type: str,
    conversation_id: str,
    current_user: User
):
    """
    Handles "typing_start" and "typing_stop" events.

    These are ephemeral — not saved to the database.
    Broadcast to everyone in the room EXCEPT the sender
    (you don't need to know you yourself are typing).
    """
    payload = {
        "type": event_type,        # "typing_start" or "typing_stop"
        "user_id": str(current_user.id),
        "username": current_user.username
    }

    # Note: no websocket to exclude here since we pass None
    # The caller passes the sender's websocket to exclude
    return payload


async def handle_read_event(
    data: dict,
    current_user: User,
    db: Session
):
    """
    Handles "mark_read" events from a client.

    Marks the message as read in the DB and broadcasts
    the read receipt to the conversation room so the sender's
    UI can update their read status indicator.
    """
    message_id = data.get("message_id")
    if not message_id:
        return

    try:
        updated_message = mark_message_read(
            message_id=UUID(message_id),
            current_user_id=current_user.id,
            db=db
        )

        broadcast_payload = {
            "type": "message_read",
            "message_id": str(updated_message.id),
            "conversation_id": str(updated_message.conversation_id),
            "read_by": str(current_user.id)
        }

        await manager.broadcast_to_conversation(
            str(updated_message.conversation_id),
            broadcast_payload
        )

    except Exception:
        # Silently ignore invalid message IDs or permission errors
        # WebSocket errors shouldn't crash the connection
        pass


async def broadcast_presence(
    user_id: str,
    username: str,
    is_online: bool,
    conversation_id: str
):
    """
    Broadcasts online/offline status to a conversation room.
    Called on connect and disconnect.
    """
    payload = {
        "type": "user_online" if is_online else "user_offline",
        "user_id": user_id,
        "username": username
    }
    await manager.broadcast_to_conversation(conversation_id, payload)
