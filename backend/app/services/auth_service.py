from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from app.models.user import User
from app.schemas.auth import SignupRequest, LoginRequest
from app.core.security import hash_password, verify_password, create_access_token


def signup_user(data: SignupRequest, db: Session) -> dict:
    """
    Registers a new user.
    
    Checks for duplicate email/username first, then creates the user.
    Returns a JWT token so the user is immediately logged in after signup.
    """
    # Check if email already exists
    existing_email = db.query(User).filter(User.email == data.email).first()
    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="An account with this email already exists"
        )

    # Check if username already taken
    existing_username = db.query(User).filter(User.username == data.username).first()
    if existing_username:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="This username is already taken"
        )

    # Hash the password before storing
    new_user = User(
        username=data.username,
        email=data.email,
        password_hash=hash_password(data.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)  # Loads the generated id, created_at etc. from DB

    # Create JWT with the user's ID as the subject
    token = create_access_token(data={"sub": str(new_user.id)})

    return {"access_token": token, "token_type": "bearer"}


def login_user(data: LoginRequest, db: Session) -> dict:
    """
    Authenticates an existing user.
    
    Deliberately uses the same error message for wrong email AND wrong
    password — this prevents attackers from knowing which one was wrong
    (called user enumeration protection).
    """
    user = db.query(User).filter(User.email == data.email).first()

    # Same error for both "user not found" and "wrong password"
    if not user or not verify_password(data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    token = create_access_token(data={"sub": str(user.id)})

    return {"access_token": token, "token_type": "bearer"}
