from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.user import User, UserRole
from app.schemas.user import UserUpdate


def list_users(
    db: Session,
    *,
    skip: int = 0,
    limit: int = 20,
    role: UserRole | None = None,
    is_active: bool | None = None,
) -> tuple[list[User], int]:
    query = db.query(User).filter(User.deleted_at.is_(None))

    if role is not None:
        query = query.filter(User.role == role)
    if is_active is not None:
        query = query.filter(User.is_active == is_active)

    total = query.count()
    items = (
        query.order_by(User.id.asc())
        .offset(skip)
        .limit(limit)
        .all()
    )
    return items, total


def get_user_by_id(db: Session, user_id: int) -> User:
    user = (
        db.query(User)
        .filter(User.id == user_id, User.deleted_at.is_(None))
        .first()
    )
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found",
        )
    return user


def update_user(
    db: Session,
    *,
    user_id: int,
    payload: UserUpdate,
    actor: User,
) -> User:
    user = get_user_by_id(db, user_id)

    if (
        user.id == actor.id
        and payload.role is not None
        and payload.role != UserRole.ADMIN
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admins cannot demote themselves",
        )

    if (
        user.id == actor.id
        and payload.is_active is False
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Admins cannot deactivate themselves",
        )

    if payload.full_name is not None:
        user.full_name = payload.full_name
    if payload.role is not None:
        user.role = payload.role
    if payload.is_active is not None:
        user.is_active = payload.is_active

    db.add(user)
    db.commit()
    db.refresh(user)
    return user
