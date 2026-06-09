from pydantic import BaseModel, EmailStr
from uuid import UUID
from datetime import datetime
from typing import Optional


class UserPublicResponse(BaseModel):
    """
    Public profile — safe to return to any authenticated user.
    Does not include email (that's private).
    """
    id: UUID
    username: str
    avatar_url: Optional[str]
    is_online: bool
    last_seen: Optional[datetime]

    class Config:
        from_attributes = True


class UserPrivateResponse(BaseModel):
    """
    Full profile — only returned to the user themselves (/users/me).
    Includes email since it's their own data.
    """
    id: UUID
    username: str
    email: str
    avatar_url: Optional[str]
    is_online: bool
    last_seen: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class UpdateProfileRequest(BaseModel):
    """
    Fields a user can update on their own profile.
    All fields are Optional — they only send what they want to change.
    """
    username: Optional[str] = None
    avatar_url: Optional[str] = None
