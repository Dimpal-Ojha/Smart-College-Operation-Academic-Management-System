from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas, database
from ..oauth2 import get_current_user

router = APIRouter(prefix="/grades", tags=["Grades"])


# ---------------- Helper: Role check ----------------
def check_role(user: models.User, allowed_roles: List[str]):
    if user.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied. Requires one of roles: {allowed_roles}"
        )


# ---------------- Assign Grade ----------------
@router.put("/", response_model=schemas.SubmissionResponse)
def assign_grade(
    grade_update: schemas.GradeUpdate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    check_role(current_user, ["teacher", "hod", "admin"])

    submission = db.query(models.Submission).filter(
        models.Submission.id == grade_update.submission_id
    ).first()

    if not submission:
        raise HTTPException(status_code=404, detail="Submission not found")

    submission.grade = grade_update.grade
    db.commit()
    db.refresh(submission)
    return submission


# ---------------- View All Grades ----------------
@router.get("/", response_model=List[schemas.SubmissionResponse])
def view_all_grades(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role == "student":
        # Students can only view their own submissions
        return db.query(models.Submission).filter(
            models.Submission.student_id == current_user.id
        ).all()

    elif current_user.role in ["teacher", "hod", "admin"]:
        # Teachers/admins can view all
        return db.query(models.Submission).all()

    raise HTTPException(status_code=403, detail="Not authorized")
