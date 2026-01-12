# ============================================================
#                   IMPORTS AND BASE SETUP
# ============================================================
from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Text, Float
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base  # Base class for SQLAlchemy models (declared in database.py)

# ============================================================
#                          USER MODEL
# ============================================================
class User(Base):
    """
    Represents a user in the system.
    Roles can be: 'admin', 'hod', 'teacher', or 'student'.
    """
    __tablename__ = "users"

    # ---------------- Columns ----------------
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(120), unique=True, nullable=False, index=True)
    password = Column(String(255), nullable=False)
    role = Column(String(20), nullable=False)  # Defines the user's role in the system

    # ---------------- Relationships ----------------
    courses_created = relationship("Course", back_populates="teacher")  # Teacher → Courses
    enrollments = relationship("Enrollment", back_populates="student")  # Student → Enrollments
    assignments_submitted = relationship(
        "Submission", back_populates="student", cascade="all, delete-orphan"
    )  # Student → Submissions
    attendance_records = relationship("Attendance", back_populates="student")  # Student → Attendance

    def __repr__(self):
        return f"<User id={self.id} username={self.username} email={self.email} role={self.role}>"

# ============================================================
#                          COURSE MODEL
# ============================================================
class Course(Base):
    """
    Represents a course offered in the college portal.
    Each course is created by a teacher and can have multiple students, assignments, and attendance records.
    """
    __tablename__ = "courses"

    # ---------------- Columns ----------------
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(150), nullable=False)
    description = Column(Text, nullable=True)
    teacher_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # ---------------- Relationships ----------------
    teacher = relationship("User", back_populates="courses_created")  # Teacher who created the course
    enrollments = relationship("Enrollment", back_populates="course", cascade="all, delete-orphan")
    assignments = relationship("Assignment", back_populates="course", cascade="all, delete-orphan")
    attendance_records = relationship("Attendance", back_populates="course", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Course id={self.id} name={self.name}>"

# ============================================================
#                          ENROLLMENT MODEL
# ============================================================
class Enrollment(Base):
    """
    Represents the relationship between students and courses.
    A student can enroll in multiple courses, and each course can have multiple students.
    """
    __tablename__ = "enrollments"

    # ---------------- Columns ----------------
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)

    # ---------------- Relationships ----------------
    student = relationship("User", back_populates="enrollments")  # Student reference
    course = relationship("Course", back_populates="enrollments")  # Course reference

    def __repr__(self):
        return f"<Enrollment id={self.id} student_id={self.student_id} course_id={self.course_id}>"

# ============================================================
#                          ATTENDANCE MODEL
# ============================================================
class Attendance(Base):
    """
    Tracks attendance records of students for each course.
    """
    __tablename__ = "attendance"

    # ---------------- Columns ----------------
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    date = Column(DateTime, default=datetime.utcnow)  # Attendance date
    status = Column(String(10), default="present")  # 'present' or 'absent'

    # ---------------- Relationships ----------------
    student = relationship("User", back_populates="attendance_records")  # Student → Attendance
    course = relationship("Course", back_populates="attendance_records")  # Course → Attendance

    def __repr__(self):
        return f"<Attendance id={self.id} student_id={self.student_id} status={self.status}>"

# ============================================================
#                          ASSIGNMENT MODEL
# ============================================================
class Assignment(Base):
    """
    Represents assignments created for a course.
    """
    __tablename__ = "assignments"

    # ---------------- Columns ----------------
    id = Column(Integer, primary_key=True, index=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # ---------------- Relationships ----------------
    course = relationship("Course", back_populates="assignments")  # Course → Assignments
    submissions = relationship("Submission", back_populates="assignment", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Assignment id={self.id} title={self.title}>"

# ============================================================
#                          SUBMISSION MODEL
# ============================================================
class Submission(Base):
    """
    Represents a student's submission for an assignment.
    Each submission is linked to a specific student and assignment.
    """
    __tablename__ = "submissions"

    # ---------------- Columns ----------------
    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("users.id"))  # Reference to student
    assignment_id = Column(Integer, ForeignKey("assignments.id"))  # Reference to assignment
    file_name = Column(String, nullable=False)  # Uploaded file name
    submitted_at = Column(DateTime, default=datetime.utcnow)  # Submission timestamp
    grade = Column(Float, nullable=True)  # Grade given by teacher (optional)

    # ---------------- Relationships ----------------
    assignment = relationship("Assignment", back_populates="submissions")  # Assignment → Submissions
    student = relationship("User", back_populates="assignments_submitted")  # Student → Submissions

    def __repr__(self):
        return f"<Submission id={self.id} student_id={self.student_id} file_name={self.file_name}>"

# ============================================================
#                  LIBRARY / LAB BOOKING MODELS
# ============================================================
class Resource(Base):
    """
    Represents a resource in the library or lab (room, lab, equipment).
    """
    __tablename__ = "resources"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)  # lab, room, equipment
    capacity = Column(Integer, nullable=True)
    location = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

    bookings = relationship("Booking", back_populates="resource")


class Booking(Base):
    """
    Represents a booking request by a student for a resource.
    """
    __tablename__ = "bookings"

    id = Column(Integer, primary_key=True, index=True)
    resource_id = Column(Integer, ForeignKey("resources.id"))
    user_id = Column(Integer, ForeignKey("users.id"))  # student id
    timeslot = Column(DateTime, nullable=False)
    status = Column(String, default="pending")  # pending / approved / rejected
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)

    resource = relationship("Resource", back_populates="bookings")
    approvals = relationship("Approval", back_populates="booking")


class Approval(Base):
    """
    Represents approval/rejection by librarian or teacher for a booking.
    """
    __tablename__ = "approvals"

    id = Column(Integer, primary_key=True, index=True)
    booking_id = Column(Integer, ForeignKey("bookings.id"))
    approver_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String, nullable=False)  # approved / rejected
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    booking = relationship("Booking", back_populates="approvals")
