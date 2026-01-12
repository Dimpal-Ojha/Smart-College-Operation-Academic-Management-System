from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas, database
from ..oauth2 import get_current_user

router = APIRouter(prefix="/assignments", tags=["Assignments"])


# ---------------- Helper: Role Check ----------------
def check_role(user: models.User, allowed_roles: List[str]):
    if user.role not in allowed_roles:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=f"Access denied. Requires one of roles: {allowed_roles}"
        )


# ---------------- Create Assignment ----------------
@router.post("/", response_model=schemas.AssignmentResponse, status_code=status.HTTP_201_CREATED)
def create_assignment(
    assignment: schemas.AssignmentCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    check_role(current_user, ["teacher", "hod", "admin"])  # ✅ only teachers/hod/admin

    # Check if course exists
    course = db.query(models.Course).filter(models.Course.id == assignment.course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    new_assignment = models.Assignment(
        course_id=assignment.course_id,
        title=assignment.title,
        description=assignment.description
    )
    db.add(new_assignment)
    db.commit()
    db.refresh(new_assignment)
    return new_assignment


# ---------------- Get All Assignments ----------------
@router.get("/", response_model=List[schemas.AssignmentResponse])
def get_assignments(
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    return db.query(models.Assignment).all()  # ✅ everyone can view


# ---------------- Get Assignment by ID ----------------
@router.get("/{assignment_id}", response_model=schemas.AssignmentResponse)
def get_assignment(
    assignment_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    assignment = db.query(models.Assignment).filter(models.Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")
    return assignment


# ---------------- Update Assignment ----------------
@router.put("/{assignment_id}", response_model=schemas.AssignmentResponse)
def update_assignment(
    assignment_id: int,
    assignment_update: schemas.AssignmentCreate,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    check_role(current_user, ["teacher", "hod", "admin"])  # ✅ only staff

    assignment = db.query(models.Assignment).filter(models.Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    assignment.title = assignment_update.title
    assignment.description = assignment_update.description
    assignment.course_id = assignment_update.course_id

    db.commit()
    db.refresh(assignment)
    return assignment


# ---------------- Delete Assignment ----------------
@router.delete("/{assignment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_assignment(
    assignment_id: int,
    db: Session = Depends(database.get_db),
    current_user: models.User = Depends(get_current_user)
):
    check_role(current_user, ["teacher", "hod", "admin"])  # ✅ only staff

    assignment = db.query(models.Assignment).filter(models.Assignment.id == assignment_id).first()
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    db.delete(assignment)
    db.commit()
    return {"detail": "Assignment deleted successfully"}
