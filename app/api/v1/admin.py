from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.deps import require_roles
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.auth import UserResponse
from app.schemas.user import UserListResponse, UserUpdate
from app.services.user_service import get_user_by_id, list_users, update_user

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/ping")
def admin_ping(current_user: User = Depends(require_roles(UserRole.ADMIN))):
    """Authorization smoke check — admin only."""
    return {
        "status": "ok",
        "role": current_user.role,
        "user_id": current_user.id,
    }


@router.get("/users", response_model=UserListResponse)
def admin_list_users(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    role: UserRole | None = None,
    is_active: bool | None = None,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    items, total = list_users(
        db,
        skip=skip,
        limit=limit,
        role=role,
        is_active=is_active,
    )
    return UserListResponse(items=items, total=total)


@router.get("/users/{user_id}", response_model=UserResponse)
def admin_get_user(
    user_id: int,
    db: Session = Depends(get_db),
    _: User = Depends(require_roles(UserRole.ADMIN)),
):
    return get_user_by_id(db, user_id)


@router.patch("/users/{user_id}", response_model=UserResponse)
def admin_update_user(
    user_id: int,
    payload: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles(UserRole.ADMIN)),
):
    return update_user(
        db,
        user_id=user_id,
        payload=payload,
        actor=current_user,
    )
