from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.security import (
    get_current_user,
    require_admin_or_superadmin,
    require_superadmin,
)
from app.db.database import get_db
from app.models.user import User
from app.services.item_service import ItemService
from app.schemas.item import (
    ItemCreate,
    ItemUpdate,
    ItemResponse,
    ItemListResponse,
)


router = APIRouter(
    prefix="/items",
    tags=["Items"],
)


@router.post(
    "",
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_item(
    item_data: ItemCreate,
    current_user: User = Depends(require_admin_or_superadmin()),
    db: Session = Depends(get_db),
):
    """
    Create new item.

    **Permissions:** ADMIN, SUPERADMIN
    """
    item = ItemService.create_item(
        db,
        current_user,
        name=item_data.name,
        category=item_data.category,
        asset_tag=item_data.asset_tag,
        description=item_data.description,
        purchase_date=item_data.purchase_date,
        purchase_cost=item_data.purchase_cost,
        condition=item_data.condition,
    )
    return item


@router.get(
    "",
    response_model=ItemListResponse,
)
def list_items(
    skip: int = 0,
    limit: int = 100,
    category: str | None = None,
    condition: str | None = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    List items.

    Permissions:
    - ADMIN/SUPERADMIN: Can list all items
    - USER: Can only list items assigned to them

    Query parameters:
    - category: Filter by category (laptop, mobile, tablet, etc.)
    - condition: Filter by condition (excellent, good, fair, poor)
    """
    items, total = ItemService.list_items(
        db,
        current_user,
        skip=skip,
        limit=limit,
        category=category,
        condition=condition,
    )

    total_pages = (total + limit - 1) // limit

    return {
        "total": total,
        "page": skip // limit + 1,
        "limit": limit,
        "total_pages": total_pages,
        "items": items,
    }


@router.get(
    "/{item_id}",
    response_model=ItemResponse,
)
def get_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """
    Get item details.

    Permissions:
    - ADMIN/SUPERADMIN: Can view any item
    - USER: Can only view items assigned to them
    """
    item = ItemService.get_item(db, current_user, item_id)
    return item


@router.put(
    "/{item_id}",
    response_model=ItemResponse,
)
def update_item(
    item_id: int,
    item_data: ItemUpdate,
    current_user: User = Depends(require_admin_or_superadmin()),
    db: Session = Depends(get_db),
):
    """
    Update item.

    **Permissions:** ADMIN, SUPERADMIN
    """
    item = ItemService.update_item(
        db,
        current_user,
        item_id,
        **item_data.model_dump(exclude_unset=True),
    )
    return item


@router.delete(
    "/{item_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_item(
    item_id: int,
    current_user: User = Depends(require_superadmin()),
    db: Session = Depends(get_db),
):
    """
    Delete item.

    **Permissions:** SUPERADMIN only
    - Cannot delete if item has active assignments
    """
    ItemService.delete_item(db, current_user, item_id)
    return None
