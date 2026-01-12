# backend/app/routers/auth.py

from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordRequestForm
from passlib.context import CryptContext
from datetime import timedelta

from .. import models, schemas, database, oauth2
from ..oauth2 import get_current_user_optional

# ---------------- Password Hashing ----------------
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def get_password_hash(password: str):
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str):
    return pwd_context.verify(plain_password, hashed_password)


# ---------------- Router ----------------
router = APIRouter(prefix="/auth", tags=["Authentication"])


# ---------------- Allowed Roles ----------------
ALLOWED_ROLES = {"student", "ta", "teacher", "hod", "admin"}


# ---------------- Register ----------------
@router.post("/register", response_model=schemas.UserResponse)
def register_user(
    user: schemas.UserCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user_optional),
):
    """
    Register a new user.
    - Public for normal roles.
    - Admin creation restricted to existing admins.
    - However, if no admin exists in DB, allow first admin registration.
    """

    # Check for existing username/email
    if db.query(models.User).filter(models.User.username == user.username).first():
        raise HTTPException(status_code=400, detail="Username already taken")
    if db.query(models.User).filter(models.User.email == user.email).first():
        raise HTTPException(status_code=400, detail="Email already registered")

    # Validate role
    if user.role not in ALLOWED_ROLES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid role. Allowed roles are: {list(ALLOWED_ROLES)}"
        )

    # Handle Admin Registration Logic
    if user.role == "admin":
        existing_admin = db.query(models.User).filter(models.User.role == "admin").first()

        # If an admin already exists, restrict new admin creation
        if existing_admin:
            if not current_user or current_user.role != "admin":
                raise HTTPException(
                    status_code=403,
                    detail="Only admins can create admin accounts"
                )
        else:
            # No admin exists → allow this first admin creation
            pass

    # Hash password
    hashed_password = get_password_hash(user.password)

    # Create new user
    db_user = models.User(
        username=user.username,
        email=user.email,
        password=hashed_password,
        role=user.role
    )

    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


# ---------------- Login ----------------
@router.post("/login", response_model=schemas.TokenResponse)
def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(database.get_db)
):
    """
    Authenticate user and return a JWT token.
    The `username` field in OAuth2PasswordRequestForm is actually the email.
    """
    db_user = db.query(models.User).filter(models.User.email == form_data.username).first()

    if not db_user or not verify_password(form_data.password, db_user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    # Create token
    access_token_expires = timedelta(minutes=oauth2.ACCESS_TOKEN_EXPIRE_MINUTES)
    token_data = {"sub": db_user.email, "role": db_user.role, "id": db_user.id}

    access_token = oauth2.create_access_token(
        data=token_data,
        expires_delta=access_token_expires
    )

    return {"access_token": access_token, "token_type": "bearer"}
