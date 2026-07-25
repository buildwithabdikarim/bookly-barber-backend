from pydantic import BaseModel, Field

from app.models.user import UserRole
from app.schemas.auth import UserResponse


class UserUpdate(BaseModel):
    """Admin-only partial update for a user account."""

    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    role: UserRole | None = None
    is_active: bool | None = None


class UserListResponse(BaseModel):
    items: list[UserResponse]
    total: int
