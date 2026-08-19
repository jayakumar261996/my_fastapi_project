from sqlalchemy.orm import Session

from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.core.enums import RoleEnum
from app.core.exceptions import (
    PermissionDeniedException,
    ResourceNotFoundException,
    DuplicateResourceException,
    SuperadminModificationException,
    InvalidTargetUserException,
)
from app.core.security import ROLE_SUPERADMIN, ROLE_ADMIN


class UserService:
    """Business logic for user operations"""

    @staticmethod
    def get_user_by_id(db: Session, user_id: int) -> User:
        """Get user by ID or raise 404"""
        user = UserRepository.get_by_id(db, user_id)
        if not user:
            raise ResourceNotFoundException("User", user_id)
        return user

    @staticmethod
    def get_profile(
        db: Session,
        current_user: User,
        target_user_id: int,
    ) -> User:
        """
        Get user profile with resource-level authorization.

        Permissions:
        - USER: Can only view own profile
        - ADMIN: Can view own + ADMIN/USER profiles (not SUPERADMIN)
        - SUPERADMIN: Can view any profile
        """
        target_user = UserService.get_user_by_id(db, target_user_id)

        # Own profile is always accessible
        if current_user.id == target_user_id:
            return target_user

        # SUPERADMIN can view anyone
        if current_user.role == ROLE_SUPERADMIN:
            return target_user

        # ADMIN can view USER and ADMIN profiles (not SUPERADMIN)
        if current_user.role == ROLE_ADMIN:
            if target_user.role != ROLE_SUPERADMIN:
                return target_user
            raise PermissionDeniedException(
                "You do not have permission to view SUPERADMIN profiles"
            )

        # USER can only view own profile
        raise PermissionDeniedException(
            "You do not have permission to view this user's profile"
        )

    @staticmethod
    def update_profile(
        db: Session,
        current_user: User,
        target_user_id: int,
        profile_data: dict,
    ) -> User:
        """
        Update user profile with resource-level authorization.

        Permissions:
        - USER: Can only update own profile
        - ADMIN: Can update own + ADMIN/USER profiles (not SUPERADMIN)
        - SUPERADMIN: Can update any profile except their own cannot demote SUPERADMIN
        """
        target_user = UserService.get_user_by_id(db, target_user_id)

        # Permission check
        if current_user.id != target_user_id:
            # Not updating self
            if current_user.role == ROLE_SUPERADMIN:
                # SUPERADMIN can update anyone except cannot change SUPERADMIN role
                if target_user.role == ROLE_SUPERADMIN:
                    raise SuperadminModificationException(
                        "Cannot modify another SUPERADMIN profile"
                    )
            elif current_user.role == ROLE_ADMIN:
                # ADMIN can update ADMIN/USER profiles (not SUPERADMIN)
                if target_user.role == ROLE_SUPERADMIN:
                    raise PermissionDeniedException(
                        "You do not have permission to modify SUPERADMIN profiles"
                    )
                # Can update other ADMIN/USER
            else:
                # USER cannot update anyone but self
                raise PermissionDeniedException(
                    "You do not have permission to update this user's profile"
                )

        # Check for duplicate employee_id if updating it
        if "employee_id" in profile_data and profile_data["employee_id"]:
            if UserRepository.employee_id_exists(db, profile_data["employee_id"]):
                existing = UserRepository.get_by_employee_id(
                    db, profile_data["employee_id"])
                if existing.id != target_user_id:
                    raise DuplicateResourceException(
                        "User", "employee_id", profile_data["employee_id"]
                    )

        # Filter out None values to allow partial updates
        update_data = {k: v for k, v in profile_data.items() if v is not None}

        # Update user
        user = UserRepository.update(db, target_user, **update_data)
        return user

    @staticmethod
    def change_user_role(
        db: Session,
        current_user: User,
        target_user_id: int,
        new_role: str,
    ) -> User:
        """
        Change user role.

        Permissions:
        - Only SUPERADMIN can change roles
        - Cannot change own role
        - Cannot change SUPERADMIN role
        """
        if current_user.role != ROLE_SUPERADMIN:
            raise PermissionDeniedException(
                "Only SUPERADMIN can change user roles"
            )

        if current_user.id == target_user_id:
            raise InvalidTargetUserException(
                "You cannot change your own role"
            )

        target_user = UserService.get_user_by_id(db, target_user_id)

        if target_user.role == ROLE_SUPERADMIN:
            raise SuperadminModificationException(
                "Cannot change SUPERADMIN role"
            )

        # Update role
        user = UserRepository.update(db, target_user, role=new_role)
        return user

    @staticmethod
    def list_users(
        db: Session,
        current_user: User,
        skip: int = 0,
        limit: int = 100,
        role: str | None = None,
        department: str | None = None,
    ) -> tuple[list[User], int]:
        """
        List users with resource-level authorization.

        Permissions:
        - ADMIN/SUPERADMIN: Can list all users
        - USER: Cannot list users
        """
        if current_user.role not in {ROLE_ADMIN, ROLE_SUPERADMIN}:
            raise PermissionDeniedException(
                "Only ADMIN and SUPERADMIN can list users"
            )

        users, total = UserRepository.get_all(
            db,
            skip=skip,
            limit=limit,
            role=role,
            department=department,
            is_active=True,
        )

        return users, total

    @staticmethod
    def deactivate_user(
        db: Session,
        current_user: User,
        target_user_id: int,
    ) -> User:
        """
        Deactivate user.

        Permissions:
        - Only SUPERADMIN can deactivate
        - Cannot deactivate self
        - Cannot deactivate another SUPERADMIN
        """
        if current_user.role != ROLE_SUPERADMIN:
            raise PermissionDeniedException(
                "Only SUPERADMIN can deactivate users"
            )

        if current_user.id == target_user_id:
            raise InvalidTargetUserException(
                "You cannot deactivate your own account"
            )

        target_user = UserService.get_user_by_id(db, target_user_id)

        if target_user.role == ROLE_SUPERADMIN:
            raise SuperadminModificationException(
                "Cannot deactivate SUPERADMIN user"
            )

        user = UserRepository.update(db, target_user, is_active=False)
        return user
