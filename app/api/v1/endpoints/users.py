from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.security import (
    ROLE_ADMIN,
    ROLE_SUPERADMIN,
    get_current_user,
    require_admin_or_superadmin,
    require_superadmin,
)
from app.db.database import get_db
from app.models.user import User
from app.services.user_service import UserService
from app.schemas.user import (
    UserResponse,
    UserProfileUpdate,
    UserRoleUpdate,
    UserListResponse,
)


router = APIRouter(
    prefix="/users",
    tags=["Users"],
)


@router.get(
    "/me",
    response_model=UserResponse,
)
def get_my_profile(
    current_user: User = Depends(get_current_user),
):
    """Get current user's profile"""
    return current_user


@router.get(
    "/{user_id}",
    response_model=UserResponse,
)
def get_user_profile(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get user profile by ID.

    Permissions:
    - USER: Can only view own profile
    - ADMIN: Can view own + ADMIN/USER profiles (not SUPERADMIN)
    - SUPERADMIN: Can view any profile
    """
    user = UserService.get_profile(db, current_user, user_id)
    return user


@router.put(
    "/{user_id}",
    response_model=UserResponse,
)
def update_user_profile(
    user_id: int,
    profile_data: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update user profile.

    Permissions:
    - USER: Can only update own profile
    - ADMIN: Can update own + ADMIN/USER profiles (not SUPERADMIN)
    - SUPERADMIN: Can update any profile
    """
    user = UserService.update_profile(
        db,
        current_user,
        user_id,
        profile_data.model_dump(exclude_unset=True),
    )
    return user


@router.patch(
    "/{user_id}",
    response_model=UserResponse,
)
def update_user(
    user_id: int,
    profile_data: UserProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Update user profile or properties.

    Permissions:
    - USER: Can only update own profile
    - ADMIN: Can update own + ADMIN/USER profiles (not SUPERADMIN)
    - SUPERADMIN: Can update any profile

    To change role (superadmin only), use separate endpoint PATCH /users/{user_id}/role
    """
    user = UserService.update_profile(
        db,
        current_user,
        user_id,
        profile_data.model_dump(exclude_unset=True),
    )
    return user


@router.post(
    "/{user_id}/status",
    response_model=UserResponse,
)
def update_user_status(
    user_id: int,
    role_data: UserRoleUpdate,
    current_user: User = Depends(require_superadmin()),
    db: Session = Depends(get_db),
):
    """
    Update user role (action endpoint).

    **Permissions:** SUPERADMIN only
    - Cannot change own role
    - Cannot change another SUPERADMIN role
    """
    user = UserService.change_user_role(
        db,
        current_user,
        user_id,
        role_data.new_role,
    )
    return user


@router.get(
    "",
    response_model=UserListResponse,
)
def list_all_users(
    skip: int = 0,
    limit: int = 100,
    role: str | None = None,
    department: str | None = None,
    current_user: User = Depends(require_admin_or_superadmin()),
    db: Session = Depends(get_db),
):
    """
    List all users.

    **Permissions:** ADMIN, SUPERADMIN

    Query parameters:
    - role: Filter by role (user, admin, superadmin)
    - department: Filter by department
    """
    users, total = UserService.list_users(
        db,
        current_user,
        skip=skip,
        limit=limit,
        role=role,
        department=department,
    )

    total_pages = (total + limit - 1) // limit

    return {
        "total": total,
        "page": skip // limit + 1,
        "limit": limit,
        "total_pages": total_pages,
        "items": users,
    }


@router.delete(
    "/{user_id}",
    response_model=UserResponse,
)
def deactivate_user(
    user_id: int,
    current_user: User = Depends(require_superadmin()),
    db: Session = Depends(get_db),
):
    """
    Deactivate (soft delete) user account.

    **Permissions:** SUPERADMIN only
    - Cannot deactivate self
    - Cannot deactivate another SUPERADMIN

    Note: This is a soft delete (sets is_active=False), not a hard delete.
    """
    user = UserService.deactivate_user(db, current_user, user_id)
    return user
