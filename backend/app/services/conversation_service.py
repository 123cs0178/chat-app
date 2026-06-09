from sqlalchemy.orm import Session, joinedload
from sqlalchemy import and_
from fastapi import HTTPException, status
from uuid import UUID
from app.models.user import User
from app.models.conversation import Conversation, ConversationParticipant
from app.models.message import Message


def get_or_create_conversation(
    current_user: User,
    participant_id: UUID,
    db: Session
) -> dict:
    """
    Core logic: find an existing one-to-one conversation between
    two users, or create a new one if it doesn't exist.

    The query finds conversations where BOTH users are participants
    by intersecting two subqueries.
    """
    # Can't start a conversation with yourself
    if current_user.id == participant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You cannot start a conversation with yourself"
        )

    # Check the other user exists
    other_user = db.query(User).filter(User.id == participant_id).first()
    if not other_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    # Find conversations where current user is a participant
    current_user_convos = (
        db.query(ConversationParticipant.conversation_id)
        .filter(ConversationParticipant.user_id == current_user.id)
        .subquery()
    )

    # From those, find ones where the other user is also a participant
    existing = (
        db.query(Conversation)
        .join(
            ConversationParticipant,
            ConversationParticipant.conversation_id == Conversation.id
        )
        .filter(
            ConversationParticipant.user_id == participant_id,
            Conversation.id.in_(current_user_convos)
        )
        .options(joinedload(Conversation.participants))
        .first()
    )

    if existing:
        return _format_conversation(existing, current_user.id, db)

    # No existing conversation — create one
    conversation = Conversation()
    db.add(conversation)
    db.flush()  # Gets the generated UUID without committing yet

    # Add both users as participants
    db.add(ConversationParticipant(
        conversation_id=conversation.id,
        user_id=current_user.id
    ))
    db.add(ConversationParticipant(
        conversation_id=conversation.id,
        user_id=participant_id
    ))

    db.commit()
    db.refresh(conversation)

    # Reload with participants eagerly
    conversation = (
        db.query(Conversation)
        .options(joinedload(Conversation.participants))
        .filter(Conversation.id == conversation.id)
        .first()
    )

    return _format_conversation(conversation, current_user.id, db)


def list_conversations(current_user: User, db: Session) -> list[dict]:
    """
    Returns all conversations for the current user,
    ordered by most recent message first.

    Uses joinedload to avoid N+1 queries.
    """
    # Get all conversation IDs this user is part of
    user_conversation_ids = (
        db.query(ConversationParticipant.conversation_id)
        .filter(ConversationParticipant.user_id == current_user.id)
        .subquery()
    )

    conversations = (
        db.query(Conversation)
        .filter(Conversation.id.in_(user_conversation_ids))
        .options(
            joinedload(Conversation.participants)
                .joinedload(ConversationParticipant.user),
            joinedload(Conversation.messages)
        )
        .all()
    )

    # Format and sort by last message time (most recent first)
    formatted = [
        _format_conversation(c, current_user.id, db)
        for c in conversations
    ]

    formatted.sort(
        key=lambda x: (
            x["last_message"]["created_at"]
            if x["last_message"] else x["created_at"]
        ),
        reverse=True
    )

    return formatted


def get_conversation_by_id(
    conversation_id: UUID,
    current_user: User,
    db: Session
) -> dict:
    """
    Returns a single conversation by ID.
    Verifies the current user is actually a participant —
    users cannot access conversations they're not part of.
    """
    conversation = (
        db.query(Conversation)
        .options(
            joinedload(Conversation.participants)
                .joinedload(ConversationParticipant.user),
            joinedload(Conversation.messages)
        )
        .filter(Conversation.id == conversation_id)
        .first()
    )

    if not conversation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Conversation not found"
        )

    # Authorization check — must be a participant
    participant_ids = [p.user_id for p in conversation.participants]
    if current_user.id not in participant_ids:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You are not a participant in this conversation"
        )

    return _format_conversation(conversation, current_user.id, db)


def _format_conversation(
    conversation: Conversation,
    current_user_id: UUID,
    db: Session
) -> dict:
    """
    Private helper — transforms a Conversation ORM object into
    the dict shape expected by ConversationResponse.

    Determines which participant is "the other user" and fetches
    the last message for the preview.
    """
    # Find the other participant (not the current user)
    other_participant = next(
        (p for p in conversation.participants if p.user_id != current_user_id),
        None
    )

    if not other_participant:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Conversation has no other participant"
        )

    # Load the other user's data
    other_user = (
        db.query(User)
        .filter(User.id == other_participant.user_id)
        .first()
    )

    # Get the most recent message for preview
    last_message = (
        db.query(Message)
        .filter(Message.conversation_id == conversation.id)
        .order_by(Message.created_at.desc())
        .first()
    )

    return {
        "id": conversation.id,
        "created_at": conversation.created_at,
        "other_user": other_user,
        "last_message": last_message
    }
