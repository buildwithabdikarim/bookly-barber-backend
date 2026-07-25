from fastapi import APIRouter, Depends

from app.core.deps import require_roles
from app.models.user import User, UserRole

router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/ping")
def admin_ping(current_user: User = Depends(require_roles(UserRole.ADMIN))):
    """Authorization smoke check — admin only."""
    return {
        "status": "ok",
        "role": current_user.role,
        "user_id": current_user.id,
    }
