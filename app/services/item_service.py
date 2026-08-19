from sqlalchemy.orm import Session

from app.models.item import Item
from app.models.user import User
from app.repositories.item_repository import ItemRepository
from app.repositories.assignment_repository import AssignmentRepository
from app.core.exceptions import (
    PermissionDeniedException,
    ResourceNotFoundException,
    DuplicateResourceException,
    CannotDeleteItemWithActiveAssignmentsException,
)
from app.core.security import ROLE_SUPERADMIN, ROLE_ADMIN


class ItemService:
    """Business logic for item operations"""

    @staticmethod
    def get_item_by_id(db: Session, item_id: int) -> Item:
        """Get item by ID or raise 404"""
        item = ItemRepository.get_by_id(db, item_id)
        if not item:
            raise ResourceNotFoundException("Item", item_id)
        return item

    @staticmethod
    def can_view_item(db: Session, current_user: User, item_id: int) -> bool:
        """
        Check if user can view an item.

        Permissions:
        - ADMIN/SUPERADMIN: Can view all items
        - USER: Can only view if item is assigned to them
        """
        if current_user.role in {ROLE_ADMIN, ROLE_SUPERADMIN}:
            return True

        # USER can only view if assigned to them
        assignment = AssignmentRepository.get_active_for_item(db, item_id)
        if assignment and assignment.assigned_to_user_id == current_user.id:
            return True

        return False

    @staticmethod
    def get_item(db: Session, current_user: User, item_id: int) -> Item:
        """
        Get item with resource-level authorization.

        Permissions:
        - ADMIN/SUPERADMIN: Can view any item
        - USER: Can only view if assigned to them
        """
        item = ItemService.get_item_by_id(db, item_id)

        if not ItemService.can_view_item(db, current_user, item_id):
            raise PermissionDeniedException(
                "You do not have permission to view this item"
            )

        return item

    @staticmethod
    def create_item(
        db: Session,
        current_user: User,
        name: str,
        category: str,
        asset_tag: str,
        **kwargs,
    ) -> Item:
        """
        Create new item.

        Permissions:
        - Only ADMIN/SUPERADMIN can create items
        """
        if current_user.role not in {ROLE_ADMIN, ROLE_SUPERADMIN}:
            raise PermissionDeniedException(
                "Only ADMIN and SUPERADMIN can create items"
            )

        # Check for duplicates
        if ItemRepository.name_exists(db, name):
            raise DuplicateResourceException("Item", "name", name)

        if ItemRepository.asset_tag_exists(db, asset_tag):
            raise DuplicateResourceException("Item", "asset_tag", asset_tag)

        # Create item
        item = Item(
            name=name,
            category=category,
            asset_tag=asset_tag,
            created_by_user_id=current_user.id,
            **kwargs,
        )

        return ItemRepository.create(db, item)

    @staticmethod
    def update_item(
        db: Session,
        current_user: User,
        item_id: int,
        **update_data,
    ) -> Item:
        """
        Update item.

        Permissions:
        - Only ADMIN/SUPERADMIN can update items
        """
        if current_user.role not in {ROLE_ADMIN, ROLE_SUPERADMIN}:
            raise PermissionDeniedException(
                "Only ADMIN and SUPERADMIN can update items"
            )

        item = ItemService.get_item_by_id(db, item_id)

        # Check for name/asset_tag duplicates
        if "name" in update_data and update_data["name"]:
            if ItemRepository.name_exists(db, update_data["name"], exclude_id=item_id):
                raise DuplicateResourceException(
                    "Item", "name", update_data["name"])

        if "asset_tag" in update_data and update_data["asset_tag"]:
            if ItemRepository.asset_tag_exists(db, update_data["asset_tag"], exclude_id=item_id):
                raise DuplicateResourceException(
                    "Item", "asset_tag", update_data["asset_tag"])

        # Filter out None values
        update_data = {k: v for k, v in update_data.items() if v is not None}

        return ItemRepository.update(db, item, **update_data)

    @staticmethod
    def delete_item(
        db: Session,
        current_user: User,
        item_id: int,
    ) -> bool:
        """
        Delete item.

        Permissions:
        - Only SUPERADMIN can delete
        - Cannot delete if item has active assignments
        """
        if current_user.role != ROLE_SUPERADMIN:
            raise PermissionDeniedException(
                "Only SUPERADMIN can delete items"
            )

        item = ItemService.get_item_by_id(db, item_id)

        # Check for active assignments
        if AssignmentRepository.has_active_assignment(db, item_id):
            raise CannotDeleteItemWithActiveAssignmentsException(item_id)

        return ItemRepository.delete(db, item_id)

    @staticmethod
    def list_items(
        db: Session,
        current_user: User,
        skip: int = 0,
        limit: int = 100,
        category: str | None = None,
        condition: str | None = None,
        assigned_to_user_id: int | None = None,
    ) -> tuple[list[Item], int]:
        """
        List items with resource-level authorization.

        Permissions:
        - ADMIN/SUPERADMIN: Can list all items
        - USER: Can only list if assigned_to_user_id=me (their own items)
        """
        if current_user.role in {ROLE_ADMIN, ROLE_SUPERADMIN}:
            # Can view all items
            items, total = ItemRepository.get_all(
                db,
                skip=skip,
                limit=limit,
                category=category,
                condition=condition,
            )
            return items, total

        # USER can only view items assigned to them
        if assigned_to_user_id and assigned_to_user_id != current_user.id:
            raise PermissionDeniedException(
                "You can only view items assigned to yourself"
            )

        # Get assignments for current user
        assignments = AssignmentRepository.get_all_for_user(
            db,
            current_user.id,
            status="assigned",
        )

        # Convert to items
        items = [assignment.item for assignment in assignments]

        # Filter by category/condition if provided
        if category:
            items = [item for item in items if item.category == category]
        if condition:
            items = [item for item in items if item.condition == condition]

        total = len(items)

        # Apply pagination
        items = items[skip: skip + limit]

        return items, total
