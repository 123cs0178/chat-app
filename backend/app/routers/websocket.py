from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db, SessionLocal
from app.core.security import decode_access_token
from app.models.user import User
from app.models.conversation import ConversationParticipant
from app.websocket.manager import manager
from app.websocket.events import (
    handle_message_event,
    handle_typing_event,
    handle_read_event,
    broadcast_presence
)
from datetime import datetime, timezone
import json

router = APIRouter(tags=["WebSocket"])


async def get_ws_user(token: str, db: Session) -> User | None:
    """
    Authenticates a WebSocket connection using a JWT token.

    Unlike HTTP routes where we use Depends(get_current_user),
    WebSockets need manual token extraction since they pass
    the token as a query parameter, not an Authorization header.

    Returns the User if valid, None if invalid.
    We return None instead of raising an exception so the
    WebSocket handler can close the connection cleanly.
    """
    if not token:
        return None

    payload = decode_access_token(token)
    if not payload:
        return None

    user_id = payload.get("sub")
    if not user_id:
        return None

    return db.query(User).filter(User.id == user_id).first()


async def verify_ws_participant(
    conversation_id: str,
    user_id: str,
    db: Session
) -> bool:
    """
    Confirms the user is a participant in this conversation.
    Returns True/False instead of raising HTTP exceptions —
    WebSockets use close codes, not HTTP status codes.
    """
    participant = (
        db.query(ConversationParticipant)
        .filter(
            ConversationParticipant.conversation_id == conversation_id,
            ConversationParticipant.user_id == user_id
        )
        .first()
    )
    return participant is not None


@router.websocket("/ws/{conversation_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    conversation_id: str,
    token: str = Query(...),
):
    """
    Main WebSocket endpoint.

    Connection URL:
        ws://localhost:8000/ws/{conversation_id}?token={jwt}

    Lifecycle:
        1. Validate JWT → get user
        2. Verify user is a conversation participant
        3. Accept connection + register in manager
        4. Update user online status in DB
        5. Broadcast presence to room
        6. Listen for events in a loop
        7. On disconnect → update last_seen, broadcast offline
    """
    # Each WebSocket gets its own DB session
    # (cannot use Depends() inside WebSocket endpoints directly)
    db: Session = SessionLocal()

    try:
        # ── 1. Authenticate ──────────────────────────────────────
        current_user = await get_ws_user(token, db)
        if not current_user:
            await websocket.accept()
            await websocket.close(code=4001, reason="Unauthorized")
            return

        # ── 2. Authorize ─────────────────────────────────────────
        is_participant = await verify_ws_participant(
            conversation_id, str(current_user.id), db
        )
        if not is_participant:
            await websocket.close(code=4003, reason="Forbidden")
            return

        # ── 3. Connect ───────────────────────────────────────────
        await manager.connect(
            websocket,
            conversation_id,
            str(current_user.id)
        )

        # ── 4. Update online status ──────────────────────────────
        current_user.is_online = True
        db.commit()

        # ── 5. Broadcast presence ────────────────────────────────
        await broadcast_presence(
            user_id=str(current_user.id),
            username=current_user.username,
            is_online=True,
            conversation_id=conversation_id
        )

        # ── 6. Event loop ────────────────────────────────────────
        while True:
            # Blocks here until the client sends something
            raw = await websocket.receive_text()

            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                # Ignore malformed messages — don't crash the connection
                continue

            event_type = data.get("type")

            if event_type == "message":
                await handle_message_event(
                    data, conversation_id, current_user, db
                )

            elif event_type in ("typing_start", "typing_stop"):
                payload = await handle_typing_event(
                    event_type, conversation_id, current_user
                )
                # Broadcast to room, excluding the sender's socket
                await manager.broadcast_to_conversation(
                    conversation_id,
                    payload,
                    exclude_websocket=websocket
                )

            elif event_type == "mark_read":
                await handle_read_event(data, current_user, db)

            # Unknown event types are silently ignored

    except WebSocketDisconnect:
        # Normal disconnect — browser closed, navigated away, etc.
        pass

    except Exception as e:
        # Unexpected error — log it but don't crash the server
        print(f"WebSocket error for user {current_user.id}: {e}")

    finally:
        # —— 7. Cleanup on disconnect —————————————
        if current_user:

            manager.disconnect(
                websocket,
                conversation_id,
                str(current_user.id)
            ) 

            # Only mark offline if user has no other active connections
            if not manager.is_user_online(str(current_user.id)):
                current_user.is_online = False
                current_user.last_seen = datetime.now(timezone.utc)
                db.commit()

                await broadcast_presence(
                    user_id=str(current_user.id),
                    username=current_user.username,
                    is_online=False,
                    conversation_id=conversation_id
                )

        db.close()
