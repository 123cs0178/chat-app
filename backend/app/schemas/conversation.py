from pydantic import BaseModel
from uuid import UUID
from datetime import datetime
from typing import Optional
from app.schemas.user import UserPublicResponse


class StartConversationRequest(BaseModel):
    """
    Body sent when starting a conversation.
    Only needs the other user's ID.
    """
    participant_id: UUID


class MessagePreview(BaseModel):
    """
    The last message shown in the conversation list sidebar.
    Gives context without loading the full message history.
    """
    id: UUID
    content: str
    sender_id: UUID
    created_at: datetime

    class Config:
        from_attributes = True


class ConversationResponse(BaseModel):
    """
    Full conversation object returned to the client.

    other_user: The person you're chatting with (not yourself).
                Computed in the service layer, not a DB column.
    last_message: Most recent message preview for the sidebar.
    """
    id: UUID
    created_at: datetime
    other_user: UserPublicResponse
    last_message: Optional[MessagePreview] = None

    class Config:
        from_attributes = True
