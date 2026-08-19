from datetime import date, datetime
from decimal import Decimal
from typing import Optional, TYPE_CHECKING
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserResponse

if TYPE_CHECKING:
    from app.schemas.assignment import AssignmentResponse


class ItemCreate(BaseModel):
    """Create new item"""
    name: str = Field(..., min_length=1, max_length=255)
    category: str = Field(..., pattern="^(laptop|mobile|tablet|id_card|charger|keyboard|mouse|monitor|headphones|docking_station|other)$")
    description: str | None = None
    asset_tag: str = Field(..., min_length=1, max_length=100)
    purchase_date: date | None = None
    purchase_cost: Decimal | None = None
    condition: str = Field("good", pattern="^(excellent|good|fair|poor)$")


class ItemUpdate(BaseModel):
    """Update item"""
    name: str | None = Field(None, min_length=1, max_length=255)
    category: str | None = Field(
        None, pattern="^(laptop|mobile|tablet|id_card|charger|keyboard|mouse|monitor|headphones|docking_station|other)$")
    description: str | None = None
    asset_tag: str | None = Field(None, min_length=1, max_length=100)
    purchase_date: date | None = None
    purchase_cost: Decimal | None = None
    condition: str | None = Field(None, pattern="^(excellent|good|fair|poor)$")


class ItemResponse(BaseModel):
    """Item response"""
    id: int
    name: str
    category: str
    description: str | None
    asset_tag: str
    purchase_date: date | None
    purchase_cost: Decimal | None
    condition: str
    created_by_user_id: int
    created_by_user: UserResponse | None = None
    created_at: datetime
    updated_at: datetime
    current_assignment: Optional["AssignmentResponse"] = None

    model_config = ConfigDict(from_attributes=True)


class ItemListResponse(BaseModel):
    """Paginated item list"""
    total: int
    page: int
    limit: int
    total_pages: int
    items: list[ItemResponse]


# Import at end to avoid circular imports
from app.schemas.assignment import AssignmentResponse  # noqa: E402

# Update forward references
ItemResponse.model_rebuild()
