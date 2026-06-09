from pydantic import BaseModel, EmailStr
from uuid import UUID
from datetime import datetime


class SignupRequest(BaseModel):
    """Data the client must send to create an account."""
    username: str
    email: EmailStr      # Pydantic validates this is a real email format
    password: str


class LoginRequest(BaseModel):
    """Data the client must send to log in."""
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    """What the server sends back after successful login/signup."""
    access_token: str
    token_type: str = "bearer"


class UserResponse(BaseModel):
    """Safe user data to return — never includes password_hash."""
    id: UUID
    username: str
    email: str
    avatar_url: str | None
    is_online: bool
    created_at: datetime

    class Config:
        from_attributes = True  # Allows converting SQLAlchemy model → Pydantic schema
