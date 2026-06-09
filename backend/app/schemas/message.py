from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional
from app.schemas.user import UserPublicResponse


class SendMessageRequest(BaseModel):
    """Body required to send a message."""
    content: str


class MessageResponse(BaseModel):
    """
    Full message object returned to the client.
    Includes sender details so the frontend doesn't need
    a separate lookup per message.
    """
    id: UUID
    conversation_id: UUID
    sender_id: Optional[UUID]
    content: str
    is_read: bool
    created_at: datetime
    sender: Optional[UserPublicResponse]

    class Config:
        from_attributes = True


class PaginatedMessagesResponse(BaseModel):
    """
    Wraps the messages list with pagination metadata.

    has_more: tells the frontend whether to show a "load more" button.
    next_cursor: the timestamp to send with the next request.
    """
    messages: list[MessageResponse]
    has_more: bool
    next_cursor: Optional[datetime]
