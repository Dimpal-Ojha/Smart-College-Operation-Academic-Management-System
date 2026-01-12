# backend/app/routers/enrollments.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload
from typing import List

from .. import models, schemas, database
from ..oauth2 import get_current_user

router = APIRouter(prefix="/enrollments", tags=["Enrollments"])


# ---------------- Helper: Role check ----------------
def check_role(user: models.User, allowed_roles: List[str]):
    """Raise 403 if user.role is not in allowed_roles"""
    if user.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied. Requires one of roles: {allowed_roles}"
        )


# ---------------- Student Enroll in a Course ----------------
@router.post("/", response_model=schemas.EnrollmentResponse, status_code=status.HTTP_201_CREATED)
def enroll_course(
    enrollment: schemas.EnrollmentCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    # Only students can enroll themselves
    check_role(current_user, ["student"])

    # Check if course exists
    course = db.query(models.Course).filter(models.Course.id == enrollment.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    # Prevent duplicate enrollment
    existing = db.query(models.Enrollment).filter(
        models.Enrollment.student_id == current_user.id,
        models.Enrollment.course_id == enrollment.course_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Already enrolled in this course")

    new_enrollment = models.Enrollment(
        student_id=current_user.id,
        course_id=enrollment.course_id
    )
    db.add(new_enrollment)
    db.commit()
    db.refresh(new_enrollment)
    return new_enrollment


# ---------------- Get All Enrollments ----------------
@router.get("/", response_model=List[schemas.EnrollmentResponse])
def get_enrollments(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    """
    Students → see only their enrollments  
    Teachers/HOD/Admin → see all enrollments
    """
    if current_user.role == "student":
        enrollments = (
            db.query(models.Enrollment)
            .options(joinedload(models.Enrollment.course))
            .filter(models.Enrollment.student_id == current_user.id)
            .all()
        )
    elif current_user.role in ["teacher", "hod", "admin"]:
        enrollments = (
            db.query(models.Enrollment)
            .options(joinedload(models.Enrollment.course))
            .all()
        )
    else:
        raise HTTPException(status_code=403, detail="Not authorized")

    return enrollments


# ---------------- Get Enrollment by ID ----------------
@router.get("/{enrollment_id}", response_model=schemas.EnrollmentResponse)
def get_enrollment(
    enrollment_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    enrollment = (
        db.query(models.Enrollment)
        .options(joinedload(models.Enrollment.course))
        .filter(models.Enrollment.id == enrollment_id)
        .first()
    )
    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")

    # Students can only view their own enrollment
    if current_user.role == "student" and enrollment.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only view your own enrollments")

    return enrollment


# ---------------- Unenroll (Delete) ----------------
@router.delete("/{enrollment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_enrollment(
    enrollment_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    enrollment = db.query(models.Enrollment).filter(models.Enrollment.id == enrollment_id).first()
    if not enrollment:
        raise HTTPException(status_code=404, detail="Enrollment not found")

    # Students can only delete their own enrollment
    if current_user.role == "student":
        if enrollment.student_id != current_user.id:
            raise HTTPException(status_code=403, detail="You cannot delete other students' enrollments")
    # Teachers/HOD/Admin can delete any enrollment
    elif current_user.role in ["teacher", "hod", "admin"]:
        pass
    else:
        raise HTTPException(status_code=403, detail="Not authorized")

    db.delete(enrollment)
    db.commit()
    return {"detail": "Enrollment deleted successfully"}
