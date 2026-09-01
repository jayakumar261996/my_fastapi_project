from datetime import datetime
from pydantic import BaseModel, EmailStr, ConfigDict, Field


class UserCreate(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(..., min_length=8)


class LoginRequest(BaseModel):
    """JSON-based login request"""
    username: str
    password: str


class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime
    updated_at: datetime

    # Profile fields
    first_name: str | None = None
    last_name: str | None = None
    phone: str | None = None
    address: str | None = None
    department: str | None = None
    designation: str | None = None
    employee_id: str | None = None
    profile_image_url: str | None = None

    model_config = ConfigDict(from_attributes=True)


class SignupResponse(BaseModel):
    """Successful signup response."""
    message: str
    user: UserResponse


class LoginResponse(BaseModel):
    """Login response with token and user info"""
    message: str
    access_token: str
    refresh_token: str
    token_type: str
    expires_in: int
    refresh_expires_in: int
    access_expires_at: datetime | None = None
    refresh_expires_at: datetime | None = None
    user: UserResponse


class UserProfileUpdate(BaseModel):
    """Update user profile fields"""
    first_name: str | None = Field(None, max_length=100)
    last_name: str | None = Field(None, max_length=100)
    phone: str | None = Field(None, max_length=20)
    address: str | None = None
    department: str | None = Field(None, max_length=100)
    designation: str | None = Field(None, max_length=100)
    employee_id: str | None = Field(None, max_length=50)


class UserRoleUpdate(BaseModel):
    """Update user role"""
    new_role: str = Field(..., pattern="^(user|admin)$")


class UserListResponse(BaseModel):
    """Paginated user list"""
    total: int
    page: int
    limit: int
    total_pages: int
    items: list[UserResponse]
