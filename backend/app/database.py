# backend/app/database.py
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# ---------------- Database URL ----------------
# Using SQLite for simplicity. You can switch to PostgreSQL/MySQL later.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./college_portal.db")

# ---------------- SQLAlchemy Engine ----------------
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if "sqlite" in DATABASE_URL else {}
)

# ---------------- Session Local ----------------
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# ---------------- Base Model ----------------
Base = declarative_base()

# ---------------- Dependency ----------------
def get_db():
    """
    Dependency to get a DB session for FastAPI routes.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------------- Create Tables Automatically ----------------
# This ensures all tables in models.py are created if they don't exist
from . import models  # Import your models to register them with Base
Base.metadata.create_all(bind=engine)
