from datetime import datetime
from typing import Optional, TYPE_CHECKING
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserResponse

if TYPE_CHECKING:
    from app.schemas.item import ItemResponse


class DocumentCreate(BaseModel):
    """Create new document"""
    file_name: str = Field(..., min_length=1, max_length=255)
    file_type: str = Field(..., min_length=1, max_length=50)
    file_size: int = Field(..., gt=0)
    cloudinary_url: str = Field(...)
    cloudinary_public_id: str = Field(..., min_length=1, max_length=255)
    document_category: str = Field(
        ...,
        pattern="^(profile_image|policy_document|maintenance_record|warranty|receipt|other)$"
    )
    description: Optional[str] = None
    related_item_id: Optional[int] = None
    related_assignment_id: Optional[int] = None


class DocumentUpdate(BaseModel):
    """Update document"""
    description: Optional[str] = None
    document_category: Optional[str] = Field(
        None,
        pattern="^(profile_image|policy_document|maintenance_record|warranty|receipt|other)$"
    )
    status: Optional[str] = Field(
        None,
        pattern="^(active|archived|deleted)$"
    )


class DocumentResponse(BaseModel):
    """Document response"""
    id: int
    file_name: str
    file_type: str
    file_size: int
    cloudinary_url: str
    cloudinary_public_id: str
    document_category: str
    description: Optional[str] = None
    owner_id: int
    created_by_user_id: int
    related_item_id: Optional[int] = None
    related_assignment_id: Optional[int] = None
    status: str
    created_at: datetime
    updated_at: datetime
    owner: Optional[UserResponse] = None
    created_by_user: Optional[UserResponse] = None

    model_config = ConfigDict(from_attributes=True)


class DocumentListResponse(BaseModel):
    """Document list response (without nested relationships)"""
    id: int
    file_name: str
    file_type: str
    file_size: int
    cloudinary_url: str
    document_category: str
    description: Optional[str] = None
    owner_id: int
    related_item_id: Optional[int] = None
    related_assignment_id: Optional[int] = None
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DocumentUploadResponse(BaseModel):
    """Response for document upload"""
    file_name: str
    file_type: str
    file_size: int
    cloudinary_url: str
    cloudinary_public_id: str
    message: str = "Document uploaded successfully"

    model_config = ConfigDict(from_attributes=True)
