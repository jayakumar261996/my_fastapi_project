from datetime import datetime, timedelta, timezone
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import (
    UserCreate,
    UserResponse,
    SignupResponse,
    LoginRequest,
    LoginResponse,
)
from app.core.security import (
    ROLE_SUPERADMIN,
    ROLE_USER,
    hash_password,
    verify_password,
    create_access_token,
    create_refresh_token,
    get_current_user,
    resolve_signup_role,
)
from app.core.config import settings
from app.core.exceptions import DuplicateResourceException, UnauthorizedException


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.post(
    "/signup",
    response_model=SignupResponse,
    status_code=status.HTTP_201_CREATED,
)
def signup(
    user_data: UserCreate,
    db: Session = Depends(get_db),
):
    """
    Register new user.

    First user automatically becomes SUPERADMIN.
    Subsequent users become USER.
    """
    # Check if username or email already exists
    if UserRepository.username_exists(db, user_data.username):
        raise DuplicateResourceException(
            "User", "username", user_data.username)

    if UserRepository.email_exists(db, user_data.email):
        raise DuplicateResourceException("User", "email", user_data.email)

    # Determine role based on existing users
    all_users = db.query(User).all()
    assigned_role = resolve_signup_role(all_users)

    # Create user
    user = User(
        username=user_data.username,
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        role=assigned_role,
    )

    user = UserRepository.create(db, user)

    return {
        "message": "User registered successfully",
        "user": user,
    }


@router.post(
    "/login",
    response_model=LoginResponse,
    status_code=status.HTTP_200_OK,
)
def login(
    credentials: LoginRequest,
    db: Session = Depends(get_db),
):
    """
    Login endpoint with JSON credentials.

    **Returns:**
    - `access_token`: JWT token for authenticated requests
    - `token_type`: Token type (bearer)
    - `expires_in`: Token expiration in seconds
    - `user`: User information (id, username, email, role, is_active)

    **Requires:**
    - `username`: User's username
    - `password`: User's password
    """
    # Find user by username
    user = UserRepository.get_by_username(db, credentials.username)

    # Check if user exists and password is correct
    if not user or not verify_password(
        credentials.password,
        user.hashed_password,
    ):
        raise UnauthorizedException("Invalid username or password")

    # Check if user account is active
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="User account is inactive",
        )

    # Create access and refresh tokens for the authenticated user.
    access_token = create_access_token(user)
    refresh_token = create_refresh_token(db, user)
    now = datetime.now(timezone.utc)

    return {
        "message": "Login successful",
        "access_token": access_token,
        "refresh_token": refresh_token,
        "token_type": "bearer",
        "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        "refresh_expires_in": settings.REFRESH_TOKEN_EXPIRE_DAYS * 24 * 60 * 60,
        "access_expires_at": now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        "refresh_expires_at": now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
        "user": user,
    }


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_current_user_profile(
    current_user: User = Depends(get_current_user),
):
    """Get current authenticated user's profile"""
    return current_user
