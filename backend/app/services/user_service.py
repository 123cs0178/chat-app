from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from uuid import UUID
from app.models.user import User
from app.schemas.user import UpdateProfileRequest


def search_users(q: str, current_user_id: UUID, db: Session) -> list[User]:
    """
    Search users by username using a case-insensitive partial match.
    Excludes the currently logged-in user from results — no point
    showing yourself when looking for someone to chat with.
    
    Returns empty list if no matches — never raises an error.
    """
    if not q or len(q.strip()) < 1:
        return []

    return (
        db.query(User)
        .filter(
            User.username.ilike(f"%{q.strip()}%"),
            User.id != current_user_id        # Exclude self
        )
        .limit(20)                            # Never return unbounded results
        .all()
    )


def get_user_by_id(user_id: UUID, db: Session) -> User:
    """
    Fetch a single user by their UUID.
    Raises 404 if the user doesn't exist.
    """
    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found"
        )

    return user


def update_profile(
    current_user: User,
    data: UpdateProfileRequest,
    db: Session
) -> User:
    """
    Updates the current user's own profile.
    
    Only updates fields that were actually sent in the request.
    If username is being changed, checks it isn't already taken.
    """
    # Check new username isn't already taken by someone else
    if data.username and data.username != current_user.username:
        existing = (
            db.query(User)
            .filter(
                User.username == data.username,
                User.id != current_user.id
            )
            .first()
        )
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This username is already taken"
            )

    # Only update fields that were provided (not None)
    update_data = data.model_dump(exclude_none=True)

    for field, value in update_data.items():
        setattr(current_user, field, value)

    db.commit()
    db.refresh(current_user)

    return current_user
