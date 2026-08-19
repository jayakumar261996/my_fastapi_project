from datetime import datetime
from typing import Optional, TYPE_CHECKING
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserResponse

if TYPE_CHECKING:
    from app.schemas.item import ItemResponse


class AssignmentCreate(BaseModel):
    """Create new assignment"""
    item_id: int
    assigned_to_user_id: int
    notes: str | None = None


class AssignmentUpdate(BaseModel):
    """Update assignment"""
    status: str | None = Field(
        None, pattern="^(assigned|returned|damaged|lost)$")
    return_date: datetime | None = None
    notes: str | None = None


class AssignmentReturnRequest(BaseModel):
    """Return item request"""
    return_date: datetime | None = None
    notes: str | None = None


class AssignmentDamageReport(BaseModel):
    """Report item damage"""
    description: str = Field(..., min_length=1)
    severity: str = Field("medium", pattern="^(low|medium|high)$")


class AssignmentLossReport(BaseModel):
    """Report item loss"""
    description: str = Field(..., min_length=1)
    incident_date: datetime | None = None


class AssignmentResponse(BaseModel):
    """Assignment response"""
    id: int
    item_id: int
    item: Optional["ItemResponse"] = None
    assigned_to_user_id: int
    assigned_to_user: UserResponse | None = None
    assigned_by_user_id: int
    assigned_by_user: UserResponse | None = None
    assignment_date: datetime
    return_date: datetime | None
    status: str
    notes: str | None
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AssignmentListResponse(BaseModel):
    """Paginated assignment list"""
    total: int
    page: int
    limit: int
    total_pages: int
    items: list[AssignmentResponse]


# Import at end to avoid circular imports
from app.schemas.item import ItemResponse  # noqa: E402

# Update forward references
AssignmentResponse.model_rebuild()
