from fastapi import APIRouter, Depends,status
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.user import User

from app.schemas.auth import (
    RefreshTokenRequest,
    TokenResponse,
    UserLogin,
    UserRegister,
    UserResponse,
)
from app.services.auth_service import (
    login_user,
    refresh_access_token,
    register_user,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)

def register(payload: UserRegister, db:Session = Depends(get_db))->User:
    return register_user(db, payload)

@router.post('/login', response_model=TokenResponse)
def login(payload: UserLogin, db:Session = Depends(get_db))-> TokenResponse:
    return login_user(db,payload)

@router.post("/refresh", response_model=TokenResponse)
def refresh(payload: RefreshTokenRequest) -> TokenResponse:
    return refresh_access_token(payload.refresh_token)


@router.get("/me", response_model=UserResponse)
def read_current_user(current_user:User = Depends(get_current_user))->User:
    return current_user