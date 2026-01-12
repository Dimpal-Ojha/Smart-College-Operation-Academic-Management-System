# backend/app/routers/courses.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from .. import models, schemas, database

router = APIRouter(
    prefix="/courses",
    tags=["Courses"]
)

# ---------------- Create Course ----------------
@router.post("/", response_model=schemas.CourseResponse)
def create_course(course: schemas.CourseCreate, db: Session = Depends(database.get_db)):
    new_course = models.Course(
        name=course.name,
        description=course.description,
        teacher_id=course.teacher_id
    )
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    return new_course

# ---------------- Read All Courses ----------------
@router.get("/", response_model=list[schemas.CourseResponse])
def get_courses(db: Session = Depends(database.get_db)):
    courses = db.query(models.Course).all()
    return courses

# ---------------- Read Single Course ----------------
@router.get("/{course_id}", response_model=schemas.CourseResponse)
def get_course(course_id: int, db: Session = Depends(database.get_db)):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    return course

# ---------------- Update Course ----------------
@router.put("/{course_id}", response_model=schemas.CourseResponse)
def update_course(course_id: int, updated_course: schemas.CourseCreate, db: Session = Depends(database.get_db)):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    # Update fields
    course.name = updated_course.name
    course.description = updated_course.description
    course.teacher_id = updated_course.teacher_id

    db.commit()
    db.refresh(course)
    return course

# ---------------- Delete Course ----------------
@router.delete("/{course_id}")
def delete_course(course_id: int, db: Session = Depends(database.get_db)):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")
    db.delete(course)
    db.commit()
    return {"detail": "Course deleted successfully"}

# =============================================================
#                  ENHANCED COURSE DETAILS
# =============================================================
@router.get("/{course_id}/details", response_model=schemas.CourseDetailResponse)
def get_course_details(course_id: int, db: Session = Depends(database.get_db)):
    course = db.query(models.Course).filter(models.Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="Course not found")

    # Assignments Mini
    assignments_list = [
        schemas.AssignmentMini(
            id=a.id,
            title=a.title,
            description=a.description,
            created_at=a.created_at
        )
        for a in course.assignments
    ]

    # Enrollments Mini
    enrollments_list = [
        schemas.EnrollmentMini(
            student_id=e.student.id,
            student_name=e.student.username
        )
        for e in course.enrollments
    ]

    return schemas.CourseDetailResponse(
        id=course.id,
        name=course.name,
        description=course.description,
        teacher_name=course.teacher.username if course.teacher else None,
        assignments=assignments_list,
        enrollments=enrollments_list
    )
