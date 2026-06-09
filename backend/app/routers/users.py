from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from uuid import UUID
from app.database import get_db
from app.dependencies import get_current_user
from app.models.user import User
from app.schemas.user import UserPublicResponse, UserPrivateResponse, UpdateProfileRequest
from app.services.user_service import search_users, get_user_by_id, update_profile

router = APIRouter(prefix="/api/users", tags=["Users"])


@router.get("/search", response_model=list[UserPublicResponse])
def search(
    q: str = Query(..., min_length=1, description="Search query"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Search for users by username.
    
    Query(...) means q is required. min_length=1 means FastAPI
    validates it has at least 1 character before calling the function.
    
    Example: GET /api/users/search?q=john
    """
    return search_users(q, current_user.id, db)


@router.get("/me", response_model=UserPrivateResponse)
def get_my_profile(current_user: User = Depends(get_current_user)):
    """
    Returns the full profile of the currently logged-in user.
    No DB call needed — get_current_user already fetched it.
    """
    return current_user


@router.patch("/me", response_model=UserPrivateResponse)
def update_my_profile(
    data: UpdateProfileRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Update the current user's own profile.
    Only sends fields you want to change.
    
    Example body: { "username": "newname" }
    """
    return update_profile(current_user, data, db)


@router.get("/{user_id}", response_model=UserPublicResponse)
def get_user(
    user_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Get any user's public profile by their UUID.
    Used when loading a chat partner's info.
    """
    return get_user_by_id(user_id, db)
