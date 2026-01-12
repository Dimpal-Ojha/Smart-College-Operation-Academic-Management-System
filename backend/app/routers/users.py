# backend/app/routers/users.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import models, schemas, database
from ..oauth2 import get_current_user
from passlib.context import CryptContext

router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# ---------------- Get All Users (optionally by role) ----------------
@router.get("/", response_model=List[schemas.UserResponse])
def get_users(
    role: Optional[str] = None,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Fetch all users or filter by role.
    Only teachers, HOD, or admin can fetch students.
    """
    # Role-based access control for students
    if role == "student" and current_user.role not in ["teacher", "hod", "admin"]:
        # TEMPORARY: allow student to fetch only themselves
        if current_user.role == "student":
            return [current_user]
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view students"
        )

    query = db.query(models.User)
    if role:
        query = query.filter(models.User.role == role)
    return query.all()


# ---------------- Get Only Students (convenience endpoint) ----------------
@router.get("/students/", response_model=List[schemas.UserResponse])
def get_students(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Fetch only users with role 'student'.
    Only teacher, HOD, or admin can access.
    """
    # TEMPORARY: allow student to fetch only themselves
    if current_user.role not in ["teacher", "hod", "admin"]:
        if current_user.role == "student":
            return [current_user]
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view students"
        )

    students = db.query(models.User).filter(models.User.role == "student").all()
    return students


# ---------------- Temporary route to create default admin ----------------
@router.post("/create-default-admin", status_code=201)
def create_default_admin(db: Session = Depends(database.get_db)):
    """
    TEMPORARY: Creates a default admin user for testing.
    Username: adminuser
    Email: admin@example.com
    Password: admin123
    """
    # Check if admin already exists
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
    return {"detail": "Default admin created", "username": admin_user.username, "email": admin_user.email}
