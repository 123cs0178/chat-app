from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from uuid import UUID
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.conversation import (
    StartConversationRequest,
    ConversationResponse
)
from app.services.conversation_service import (
    get_or_create_conversation,
    list_conversations,
    get_conversation_by_id
)

router = APIRouter(prefix="/api/conversations", tags=["Conversations"])


@router.post("/", response_model=ConversationResponse, status_code=200)
def start_conversation(
    data: StartConversationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Start a new conversation or return the existing one.

    Idempotent — calling this multiple times with the same
    participant_id always returns the same conversation.
    Status 200 (not 201) because we may be returning an existing resource.
    """
    return get_or_create_conversation(current_user, data.participant_id, db)


@router.get("/", response_model=list[ConversationResponse])
def get_my_conversations(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    List all conversations for the current user,
    sorted by most recent message.
    """
    return list_conversations(current_user, db)


@router.get("/{conversation_id}", response_model=ConversationResponse)
def get_conversation(
    conversation_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get a specific conversation by ID.
    Returns 403 if the current user is not a participant.
    """
    return get_conversation_by_id(conversation_id, current_user, db)
