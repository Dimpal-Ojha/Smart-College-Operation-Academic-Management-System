from datetime import datetime, timedelta
from jose import JWTError, jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from . import models, database

# ---------------------------
# JWT Config
# ---------------------------
SECRET_KEY = "your_secret_key_here"   # ⚠️ production में strong secret रखो (env से load करो)
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

# FastAPI OAuth2 Scheme (login endpoint का URL देना जरूरी है)
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# ---------------------------
# Create Access Token
# ---------------------------
def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """
    Create JWT token with user data.
    """
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

# ---------------------------
# Verify Token
# ---------------------------
def verify_access_token(token: str, credentials_exception: HTTPException) -> dict:
    """
    Decode JWT token and return user data (email and role).
    """
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        role: str = payload.get("role")
        if not email or not role:
            raise credentials_exception
        return {"email": email, "role": role}
    except JWTError:
        raise credentials_exception

# ---------------------------
# Get Current User from DB
# ---------------------------
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(database.get_db)
):
    """
    Get user object from database using JWT token.
    """
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    token_data = verify_access_token(token, credentials_exception)
    user = db.query(models.User).filter(models.User.email == token_data["email"]).first()
    if user is None:
        raise credentials_exception
    return user

# ---------------------------
# Role-Based Access
# ---------------------------
def get_current_active_user(allowed_roles: list[str]):
    """
    Dependency function to check if the current user has allowed roles.
    Example usage:
        @app.get("/student-data")
        def student_data(user=Depends(get_current_active_user(["student"]))):
            ...
    """
    def role_checker(current_user=Depends(get_current_user)):
        if current_user.role not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Allowed roles: {allowed_roles}"
            )
        return current_user
    return role_checker
