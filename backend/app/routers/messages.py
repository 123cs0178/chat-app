from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from uuid import UUID
from datetime import datetime
from typing import Optional
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.message import (
    SendMessageRequest,
    MessageResponse,
    PaginatedMessagesResponse
)
from app.services.message_service import (
    get_messages,
    send_message,
    mark_message_read
)

router = APIRouter(tags=["Messages"])


@router.get(
    "/api/conversations/{conversation_id}/messages",
    response_model=PaginatedMessagesResponse
)
def fetch_messages(
    conversation_id: UUID,
    limit: int = Query(default=50, ge=1, le=100),
    before: Optional[datetime] = Query(default=None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Fetch paginated message history for a conversation.

    First load:    GET /api/conversations/{id}/messages
    Next page:     GET /api/conversations/{id}/messages?before=2024-01-15T10:30:00
    Custom limit:  GET /api/conversations/{id}/messages?limit=25

    limit is capped at 100 server-side regardless of what's requested.
    """
    return get_messages(
        conversation_id=conversation_id,
        current_user_id=current_user.id,
        db=db,
        limit=limit,
        before=before
    )


@router.post(
    "/api/conversations/{conversation_id}/messages",
    response_model=MessageResponse,
    status_code=201
)
def create_message(
    conversation_id: UUID,
    data: SendMessageRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Send a message via HTTP.

    This is the REST fallback for sending messages.
    In normal operation, messages are sent via WebSocket (Module 7).
    This endpoint is useful for: testing, offline queueing,
    and as the underlying save function WebSockets will reuse.
    """
    return send_message(
        conversation_id=conversation_id,
        sender_id=current_user.id,
        content=data.content,
        db=db
    )


@router.patch(
    "/api/messages/{message_id}/read",
    response_model=MessageResponse
)
def read_message(
    message_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Mark a specific message as read.
    Only the recipient (non-sender) can mark a message as read.
    """
    return mark_message_read(
        message_id=message_id,
        current_user_id=current_user.id,
        db=db
    )
