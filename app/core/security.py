import hashlib
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.enums import RoleEnum
from app.core.exceptions import UnauthorizedException, InvalidRoleException, UserInactiveException
from app.db.database import get_db
from app.models.refresh_token import RefreshTokenSession
from app.models.user import User
from app.repositories.refresh_token_repository import RefreshTokenRepository


# Legacy role constants for backward compatibility
ROLE_SUPERADMIN = RoleEnum.SUPERADMIN.value
ROLE_ADMIN = RoleEnum.ADMIN.value
ROLE_USER = RoleEnum.USER.value


pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto",
)

bearer_scheme = HTTPBearer(
    description="Enter the access token issued by /api/v1/auth/login.",
)


def resolve_signup_role(existing_users) -> str:
    """Determine role for new user based on existing users"""
    roles = []

    for user in existing_users or []:
        role = getattr(user, "role", user)
        roles.append(role)

    if ROLE_SUPERADMIN in roles:
        return ROLE_USER

    return ROLE_SUPERADMIN


def can_access_role(current_user: User, required_role: str) -> bool:
    """Check if current user can access required role"""
    if current_user is None:
        return False

    if current_user.role == ROLE_SUPERADMIN:
        return True

    if required_role == ROLE_USER:
        return current_user.role in {ROLE_USER, ROLE_ADMIN}

    return current_user.role == required_role


def hash_password(password: str) -> str:
    """Hash password using bcrypt"""
    return pwd_context.hash(password)  # type: ignore


def verify_password(
    plain_password: str,
    hashed_password: str,
) -> bool:
    """Verify password against hash"""
    return pwd_context.verify(
        plain_password,
        hashed_password,
    )


def create_access_token(user: User, expires_delta: timedelta | None = None):
    """Create JWT access token for normal API access."""
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )

    payload = {
        "sub": str(user.id),
        "username": user.username,
        "role": user.role,
        "token_type": "access",
        "exp": expire,
        "iat": datetime.now(timezone.utc),
    }

    encoded_jwt = jwt.encode(
        payload,
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )

    return encoded_jwt


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_refresh_token(db: Session, user: User, *, family_id: str | None = None) -> str:
    """Create a refresh token for the given user and persist its session hash."""
    if not user or not user.id:
        raise UnauthorizedException("Invalid user for refresh token")

    jti = uuid4().hex
    family = family_id or uuid4().hex
    expires_delta = timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    expire = datetime.now(timezone.utc) + expires_delta

    refresh_token = jwt.encode(
        {
            "sub": str(user.id),
            "jti": jti,
            "family_id": family,
            "token_type": "refresh",
            "iat": datetime.now(timezone.utc),
            "exp": expire,
        },
        settings.SECRET_KEY,
        algorithm=settings.ALGORITHM,
    )

    RefreshTokenRepository.create(
        db,
        user_id=user.id,
        jti=jti,
        family_id=family,
        token_hash=hash_refresh_token(refresh_token),
        expires_at=expire.replace(tzinfo=None),
    )

    return refresh_token


def validate_access_token(token: str, db: Session) -> User:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
    except (JWTError, ValueError):
        raise UnauthorizedException("Invalid access token")

    if payload.get("token_type") != "access":
        raise UnauthorizedException("Wrong token type provided")

    user_id = payload.get("sub")
    if user_id is None:
        raise UnauthorizedException("Access token missing subject")

    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        raise UnauthorizedException("User not found")

    if not user.is_active:
        raise UserInactiveException()

    return user


def validate_refresh_token(token: str, db: Session) -> User:
    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
    except (JWTError, ValueError):
        raise UnauthorizedException("Invalid refresh token")

    if payload.get("token_type") != "refresh":
        raise UnauthorizedException("Wrong token type provided")

    user_id = payload.get("sub")
    jti = payload.get("jti")
    if user_id is None or jti is None:
        raise UnauthorizedException("Refresh token missing required claims")

    session = db.query(RefreshTokenSession).filter(
        RefreshTokenSession.jti == jti).first()
    if session is None:
        raise UnauthorizedException("Refresh token not recognized")

    if hash_refresh_token(token) != session.token_hash:
        RefreshTokenRepository.revoke_family(
            db, session.family_id, reason="token_hash_mismatch")
        raise UnauthorizedException("Refresh token is invalid")

    if session.revoked_at or not session.is_active:
        if session.revoked_reason in {"rotated", "logout", "user_inactive", "user_not_found", "expired"}:
            raise UnauthorizedException("Refresh token has been revoked")

        RefreshTokenRepository.revoke_family(
            db, session.family_id, reason="token_reuse_detected")
        raise UnauthorizedException("Refresh token has been revoked")

    if session.expires_at < datetime.utcnow():
        RefreshTokenRepository.revoke(db, session, reason="expired")
        raise UnauthorizedException("Refresh token expired")

    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None:
        RefreshTokenRepository.revoke(db, session, reason="user_not_found")
        raise UnauthorizedException("User not found")

    if not user.is_active:
        RefreshTokenRepository.revoke(db, session, reason="user_inactive")
        raise UserInactiveException()

    return user


def revoke_refresh_token(db: Session, refresh_token: str, reason: str = "logout") -> bool:
    try:
        payload = jwt.decode(
            refresh_token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
    except (JWTError, ValueError):
        raise UnauthorizedException("Invalid refresh token")

    jti = payload.get("jti")
    if not jti:
        raise UnauthorizedException("Refresh token missing jti")

    session = db.query(RefreshTokenSession).filter(
        RefreshTokenSession.jti == jti).first()
    if session is None:
        return False

    if hash_refresh_token(refresh_token) != session.token_hash:
        RefreshTokenRepository.revoke_family(
            db, session.family_id, reason="token_hash_mismatch")
        raise UnauthorizedException("Refresh token is invalid")

    RefreshTokenRepository.revoke(db, session, reason=reason)
    return True


def rotate_refresh_token(db: Session, old_refresh_token: str):
    payload = jwt.decode(
        old_refresh_token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
    )

    if payload.get("token_type") != "refresh":
        raise UnauthorizedException("Wrong token type provided")

    user_id = payload.get("sub")
    old_jti = payload.get("jti")
    family_id = payload.get("family_id")

    if user_id is None or old_jti is None:
        raise UnauthorizedException("Refresh token missing required claims")

    user = db.query(User).filter(User.id == int(user_id)).first()
    if user is None or not user.is_active:
        raise UnauthorizedException("User is not active")

    current_session = db.query(RefreshTokenSession).filter(
        RefreshTokenSession.jti == old_jti).first()
    if current_session is None:
        raise UnauthorizedException("Refresh token not recognized")

    if hash_refresh_token(old_refresh_token) != current_session.token_hash:
        RefreshTokenRepository.revoke_family(
            db, current_session.family_id, reason="token_hash_mismatch")
        raise UnauthorizedException("Refresh token is invalid")

    if current_session.revoked_at or not current_session.is_active:
        RefreshTokenRepository.revoke_family(
            db, current_session.family_id, reason="reuse_detected")
        raise UnauthorizedException("Refresh token has already been used")

    current_session.revoked_at = datetime.utcnow()
    current_session.revoked_reason = "rotated"
    current_session.is_active = False
    current_session.last_used_at = datetime.utcnow()

    family = family_id or current_session.family_id
    new_refresh_token = create_refresh_token(db, user, family_id=family)
    new_access_token = create_access_token(user)

    db.commit()

    return new_access_token, new_refresh_token


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """Extract and validate current access token for API authentication."""
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
    except (JWTError, ValueError):
        raise UnauthorizedException("Invalid access token")

    if payload.get("token_type") != "access":
        raise UnauthorizedException("Wrong token type provided")

    user_id = payload.get("sub")
    if user_id is None:
        raise UnauthorizedException("Access token missing subject")

    user_id = int(user_id)
    user = db.query(User).filter(User.id == user_id).first()

    if user is None:
        raise UnauthorizedException("User not found")

    if not user.is_active:
        raise UserInactiveException()

    return user


def require_role(required_role: str):
    """Dependency for checking required role"""
    def role_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:
        if not can_access_role(current_user, required_role):
            raise InvalidRoleException()
        return current_user

    return role_checker


def require_admin_or_superadmin():
    """Dependency for ADMIN or SUPERADMIN role"""
    def role_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:
        if current_user.role not in {ROLE_ADMIN, ROLE_SUPERADMIN}:
            raise InvalidRoleException()
        return current_user

    return role_checker


def require_superadmin():
    """Dependency for SUPERADMIN role only"""
    def role_checker(
        current_user: User = Depends(get_current_user),
    ) -> User:
        if current_user.role != ROLE_SUPERADMIN:
            raise InvalidRoleException()
        return current_user

    return role_checker
