from sqlalchemy.orm import Session, joinedload
from fastapi import HTTPException, status
from uuid import UUID
from datetime import datetime
from typing import Optional
from app.models.message import Message
from app.models.conversation import Conversation, ConversationParticipant
from app.models.user import User


def verify_participant(
    conversation_id: UUID,
    user_id: UUID,
    db: Session
) -> Conversation:
    """
    Reusable guard — confirms the user is a participant in
    the conversation. Used by every message endpoint.

    Returns the conversation if authorized, raises 403/404 otherwise.
    This is the same authorization pattern as the conversation module,
    extracted into a helper so we don't repeat it.
    """
    conversation = (
        db.query(Conversation)
        .filter(Conversation.id == conversation_id)
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    is_participant = (
        db.query(ConversationParticipant)
        .filter(
            ConversationParticipant.conversation_id == conversation_id,
            ConversationParticipant.user_id == user_id
        )
        .first()
    )

    if not is_participant:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a participant in this conversation"
        )

    return conversation


def get_messages(
    conversation_id: UUID,
    current_user_id: UUID,
    db: Session,
    limit: int = 50,
    before: Optional[datetime] = None
) -> dict:
    """
    Fetches messages with cursor-based pagination.

    before: ISO timestamp cursor — returns messages older than this.
            On first load, omit this to get the most recent messages.
            On subsequent loads, pass the oldest message's created_at.

    Returns messages in ascending order (oldest first) so the
    frontend can render them top-to-bottom naturally.
    """
    verify_participant(conversation_id, current_user_id, db)

    query = (
        db.query(Message)
        .options(joinedload(Message.sender))
        .filter(Message.conversation_id == conversation_id)
    )

    # Apply cursor if provided
    if before:
        query = query.filter(Message.created_at < before)

    # Fetch one extra to determine if there are more pages
    messages = (
        query
        .order_by(Message.created_at.desc())
        .limit(limit + 1)
        .all()
    )

    # If we got limit+1, there are more messages beyond this page
    has_more = len(messages) > limit
    if has_more:
        messages = messages[:limit]  # Trim the extra one

    # Reverse so messages are oldest-first for display
    messages.reverse()

    next_cursor = messages[0].created_at if has_more and messages else None

    return {
        "messages": messages,
        "has_more": has_more,
        "next_cursor": next_cursor
    }


def send_message(
    conversation_id: UUID,
    sender_id: UUID,
    content: str,
    db: Session
) -> Message:
    """
    Saves a new message to the database.

    This function is intentionally simple and reusable —
    the WebSocket handler in Module 7 will call this exact
    function, then additionally broadcast to connected clients.

    Validates content isn't empty or whitespace only.
    """
    verify_participant(conversation_id, sender_id, db)

    content = content.strip()
    if not content:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Message content cannot be empty"
        )

    message = Message(
        conversation_id=conversation_id,
        sender_id=sender_id,
        content=content
    )

    db.add(message)
    db.commit()
    db.refresh(message)

    # Load sender relationship so the response includes sender details
    message = (
        db.query(Message)
        .options(joinedload(Message.sender))
        .filter(Message.id == message.id)
        .first()
    )

    return message


def mark_message_read(
    message_id: UUID,
    current_user_id: UUID,
    db: Session
) -> Message:
    """
    Marks a specific message as read.

    Only the recipient can mark a message as read —
    not the sender. A message you sent is already
    "seen" by you — marking your own messages read
    would corrupt read receipt logic.
    """
    message = (
        db.query(Message)
        .options(joinedload(Message.sender))
        .filter(Message.id == message_id)
        .first()
    )

    if not message:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Message not found"
        )

    # Verify user is a participant in this message's conversation
    verify_participant(message.conversation_id, current_user_id, db)

    # Only recipient can mark as read
    if message.sender_id == current_user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot mark your own message as read"
        )

    if not message.is_read:
        message.is_read = True
        db.commit()
        db.refresh(message)

    return message
