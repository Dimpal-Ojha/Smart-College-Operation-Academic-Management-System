# backend/app/routers/attendance.py
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas, database
from ..oauth2 import get_current_user

router = APIRouter(prefix="/attendance", tags=["Attendance"])


# ---------------- Helper: Role check ----------------
def check_role(user: models.User, allowed_roles: List[str]):
    if user.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied. Requires one of roles: {allowed_roles}"
        )


# ---------------- Mark Attendance ----------------
@router.post("/", response_model=schemas.AttendanceResponse, status_code=status.HTTP_201_CREATED)
def mark_attendance(
    attendance: schemas.AttendanceCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    check_role(current_user, ["teacher", "hod", "admin"])

    # Check if student exists
    student = db.query(models.User).filter(
        models.User.id == attendance.student_id,
        models.User.role == "student"
    ).first()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    # Check if course exists
    course = db.query(models.Course).filter(models.Course.id == attendance.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    # Prevent duplicate attendance for same student + course
    existing = db.query(models.Attendance).filter(
        models.Attendance.student_id == attendance.student_id,
        models.Attendance.course_id == attendance.course_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Attendance already marked for this student in this course")

    new_attendance = models.Attendance(
        student_id=attendance.student_id,
        course_id=attendance.course_id,
        status=attendance.status
    )
    db.add(new_attendance)
    db.commit()
    db.refresh(new_attendance)
    return new_attendance


# ---------------- Get All Attendance ----------------
@router.get("/", response_model=List[schemas.AttendanceResponse])
def get_all_attendance(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    if current_user.role == "student":
        return db.query(models.Attendance).filter(
            models.Attendance.student_id == current_user.id
        ).all()

    elif current_user.role in ["teacher", "hod", "admin"]:
        return db.query(models.Attendance).all()

    raise HTTPException(status_code=403, detail="Not authorized")


# ---------------- Get Attendance by ID ----------------
@router.get("/{attendance_id}", response_model=schemas.AttendanceResponse)
def get_attendance(
    attendance_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    record = db.query(models.Attendance).filter(models.Attendance.id == attendance_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Attendance record not found")

    if current_user.role == "student" and record.student_id != current_user.id:
        raise HTTPException(status_code=403, detail="You can only view your own attendance")

    return record


# ---------------- Update Attendance ----------------
@router.put("/{attendance_id}", response_model=schemas.AttendanceResponse)
def update_attendance(
    attendance_id: int,
    attendance_update: schemas.AttendanceUpdate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    check_role(current_user, ["teacher", "hod", "admin"])

    record = db.query(models.Attendance).filter(models.Attendance.id == attendance_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Attendance record not found")

    record.status = attendance_update.status
    db.commit()
    db.refresh(record)
    return record


# ---------------- Delete Attendance ----------------
@router.delete("/{attendance_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_attendance(
    attendance_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    check_role(current_user, ["teacher", "hod", "admin"])

    record = db.query(models.Attendance).filter(models.Attendance.id == attendance_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="Attendance record not found")

    db.delete(record)
    db.commit()
    return
