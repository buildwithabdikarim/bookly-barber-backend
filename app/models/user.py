from datetime import datetime

from sqlalchemy import Column,Integer,String,Boolean,DateTime,Enum
from sqlalchemy.sql import func
from app.db import Base
from enum import Enum as PyEnum

# User Roles
class UserRole(str,PyEnum):
    CUSTOMER = "customer"
    BARBER = "barber"
    ADMIN = "admin"
    SHOP_OWNER = "shop_owner"


class User(Base):
    __tablename__ = "users"

    # Primary Key
    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    # Login credentials
    email = Column(
        String,
        unique=True,
        index=True,
        nullable=True
    )

    phone = Column(
        String,
        index=True,
        unique=True,
        nullable=True
    )
    hashed_password = Column(
        String,
        nullable=False
    )

    # Profile Information
    full_name = Column(
        String,
        nullable=False
    )

    # Authorization
    role = Column(
        Enum(UserRole),
        default= UserRole.CUSTOMER,
        nullable=False
    )

    # Account Status
    is_active = Column(
        Boolean,
        default=True
    )

    # Soft delete field
    deleted_at = Column(
        DateTime(timezone=True),
        nullable=True,
        default=None
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )