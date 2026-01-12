# backend/app/seed.py
from sqlalchemy.orm import Session
from app.database import SessionLocal, engine, Base
from app.models import User, Course, Assignment, Submission
from datetime import datetime

# ----------------- Create Tables -----------------
Base.metadata.create_all(bind=engine)

# ----------------- Seed Function -----------------
def seed():
    db: Session = SessionLocal()

    # ----- Clear existing data (optional) -----
    db.query(Submission).delete()
    db.query(Assignment).delete()
    db.query(Course).delete()
    db.query(User).delete()
    db.commit()

    # ----- Create Users -----
    teacher = User(username="teacher1", email="teacher1@example.com", password="password", role="teacher")
    student = User(username="student1", email="student1@example.com", password="password", role="student")
    db.add_all([teacher, student])
    db.commit()
    db.refresh(teacher)
    db.refresh(student)

    # ----- Create Course -----
    course = Course(name="Math 101", description="Basic Math Course", teacher_id=teacher.id)
    db.add(course)
    db.commit()
    db.refresh(course)

    # ----- Create Assignment -----
    assignment = Assignment(course_id=course.id, title="Algebra Homework", description="Solve algebra problems")
    db.add(assignment)
    db.commit()
    db.refresh(assignment)

    # ----- Create Submission -----
    submission = Submission(
        assignment_id=assignment.id,
        student_id=student.id,
        content="Here is my homework submission",
        submitted_at=datetime.utcnow()
    )
    db.add(submission)
    db.commit()

    db.close()
    print("✅ Database seeded successfully!")

# ----------------- Run Seed -----------------
if __name__ == "__main__":
    seed()
