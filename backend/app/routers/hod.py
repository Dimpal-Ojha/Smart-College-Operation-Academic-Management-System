from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas, database

router = APIRouter(prefix="/hod", tags=["HOD"])

# ---------------- Test endpoint ----------------
@router.get("/test")
def test_hod():
    return {"message": "HOD router works!"}

# ---------------- Get all students in a department ----------------
@router.get("/students/{department}", response_model=list[schemas.UserResponse])
def get_students_by_department(department: str, db: Session = Depends(database.get_db)):
    students = db.query(models.User).filter(models.User.role == "student", models.User.department == department).all()
    if not students:
        raise HTTPException(status_code=404, detail="No students found in this department")
    return students

# ---------------- Get all assignments in a department ----------------
@router.get("/assignments/{department}", response_model=list[schemas.AssignmentResponse])
def get_assignments_by_department(department: str, db: Session = Depends(database.get_db)):
    assignments = db.query(models.Assignment).join(models.Course).filter(models.Course.department == department).all()
    return assignments

# ---------------- Get departmental analytics ----------------
@router.get("/analytics/{department}")
def get_department_analytics(department: str, db: Session = Depends(database.get_db)):
    total_students = db.query(models.User).filter(models.User.role == "student", models.User.department == department).count()
    total_assignments = db.query(models.Assignment).join(models.Course).filter(models.Course.department == department).count()
    total_submissions = db.query(models.Submission).join(models.Assignment).join(models.Course).filter(models.Course.department == department).count()

    return {
        "department": department,
        "total_students": total_students,
        "total_assignments": total_assignments,
        "total_submissions": total_submissions
    }
