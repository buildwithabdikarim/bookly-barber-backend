from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session, declarative_base

from app.core.config import get_settings

settings = get_settings()

Base = declarative_base() 

# Create Database Engine
engine = create_engine(
    settings.database_url,
    echo=settings.app_debug,
)

# Create Session Factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

# Base class for all database models

# Dependency for FastAPI
def get_db():
    db: Session = SessionLocal()

    try:
        yield db
    finally:
        db.close()