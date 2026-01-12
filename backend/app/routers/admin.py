# backend/app/routers/admin.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import models, database, schemas
from ..oauth2 import get_current_user
from passlib.context import CryptContext

router = APIRouter(prefix="/admin", tags=["Admin"])

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ---------------- Helper: Check if user is admin ----------------
def admin_required(user: models.User):
    if user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only admins can access this route"
        )
    return True

# ---------------- Get All Users ----------------
@router.get("/users", response_model=List[schemas.UserResponse])
def get_users(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    admin_required(current_user)
    users = db.query(models.User).all()
    return users

# ---------------- Get Single User ----------------
@router.get("/users/{user_id}", response_model=schemas.UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    admin_required(current_user)
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

# ---------------- Create User ----------------
@router.post("/users", response_model=schemas.UserResponse)
def create_user(
    user: schemas.UserCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    admin_required(current_user)

    # Check if email already exists
    existing_user = db.query(models.User).filter(models.User.email == user.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")

    # Hash password before storing
    hashed_password = pwd_context.hash(user.password)
    new_user = models.User(
        username=user.username,
        email=user.email,
        password=hashed_password,
        role=user.role
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user

# ---------------- Delete User ----------------
@router.delete("/users/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    admin_required(current_user)
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    db.delete(user)
    db.commit()
    return {"detail": "User deleted successfully"}

# ---------------- Optional: Test Route ----------------
@router.get("/test")
def admin_test(current_user: models.User = Depends(get_current_user)):
    admin_required(current_user)
    return {"detail": f"Hello {current_user.username}, you are an admin!"}

# ---------------- Create Default Admin (Temporary) ----------------
@router.post("/create-admin")
def create_admin(db: Session = Depends(database.get_db)):
    """
    Creates a default admin user for testing.
    Prevents duplicate admin creation.
    """
    existing_admin = db.query(models.User).filter(models.User.role == "admin").first()
    if existing_admin:
        raise HTTPException(status_code=400, detail="Admin user already exists")

    hashed_password = pwd_context.hash("admin123")
    admin_user = models.User(
        username="adminuser",
        email="admin@example.com",
        password=hashed_password,
        role="admin"
    )
    db.add(admin_user)
    db.commit()
    db.refresh(admin_user)
    return {"detail": "Admin user created", "username": admin_user.username, "email": admin_user.email}
