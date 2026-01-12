from pydantic import BaseModel, EmailStr
from typing import Optional, List
from enum import Enum
from datetime import datetime

# ---------------- Roles Enum ----------------
class RoleEnum(str, Enum):
    student = "student"
    ta = "ta"
    teacher = "teacher"
    hod = "hod"
    admin = "admin"

# ---------------- Auth Schemas ----------------
class UserCreate(BaseModel):
    username: str
    email: EmailStr
    password: str
    role: RoleEnum

class UserResponse(BaseModel):
    id: int
    username: str
    email: EmailStr
    role: RoleEnum

    class Config:
        from_attributes = True  # ✅ Pydantic v2

class TokenResponse(BaseModel):
    access_token: str
    token_type: str

# ---------------- Course Schemas ----------------
class CourseBase(BaseModel):
    name: str
    description: Optional[str] = None

class CourseCreate(CourseBase):
    teacher_id: int

class CourseResponse(CourseBase):
    id: int
    teacher_id: int

    class Config:
        from_attributes = True  # ✅ updated

# ---------------- Assignment Schemas ----------------
class AssignmentCreate(BaseModel):
    course_id: int
    title: str
    description: Optional[str] = None

class AssignmentResponse(BaseModel):
    id: int
    course_id: int
    title: str
    description: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True  # ✅ updated

# ---------------- Attendance Schemas ----------------
class AttendanceCreate(BaseModel):
    student_id: int
    course_id: int
    status: str  # "present" / "absent"

class AttendanceUpdate(BaseModel):
    status: str

class AttendanceResponse(BaseModel):
    id: int
    student_id: int
    course_id: int
    status: str
    date: datetime

    class Config:
        from_attributes = True  # ✅ updated

# ---------------- Enrollment Schemas ----------------
class CourseMini(BaseModel):
    id: int
    name: str
    description: Optional[str]

    class Config:
        from_attributes = True  # ✅ updated

class EnrollmentCreate(BaseModel):
    course_id: int  # student_id will come from current user

class EnrollmentResponse(BaseModel):
    id: int
    student_id: int
    course: CourseMini

    class Config:
        from_attributes = True  # ✅ updated

# ---------------- Submission Schemas ----------------
class SubmissionCreate(BaseModel):
    assignment_id: int
    student_id: int
    content: str

class SubmissionUpdate(BaseModel):
    content: Optional[str] = None
    grade: Optional[str] = None

class SubmissionResponse(BaseModel):
    id: int
    assignment_id: int
    student_id: int
    content: str
    grade: Optional[str] = None
    submitted_at: Optional[datetime] = None

    class Config:
        from_attributes = True  # ✅ updated

# ---------------- Grade Schemas ----------------
class GradeUpdate(BaseModel):
    submission_id: int
    grade: str

# =============================================================
#              ENHANCED COURSE DETAIL SCHEMAS
# =============================================================
class EnrollmentMini(BaseModel):
    student_id: int
    student_name: str

    class Config:
        from_attributes = True

class AssignmentMini(BaseModel):
    id: int
    title: str
    description: Optional[str]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True

class CourseDetailResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    teacher_name: Optional[str]
    assignments: List[AssignmentMini] = []
    enrollments: List[EnrollmentMini] = []

    class Config:
        from_attributes = True

# =============================================================
#              LIBRARY / LAB BOOKING SCHEMAS
# =============================================================
# ---------------- Resource Schemas ----------------
class ResourceBase(BaseModel):
    name: str
    type: str
    capacity: Optional[int] = None
    location: Optional[str] = None

class ResourceCreate(ResourceBase):
    pass

class ResourceResponse(ResourceBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ---------------- Booking Schemas ----------------
class BookingBase(BaseModel):
    resource_id: int
    user_id: int
    timeslot: datetime

class BookingCreate(BookingBase):
    pass

class BookingResponse(BookingBase):
    id: int
    status: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# ---------------- Approval Schemas ----------------
class ApprovalBase(BaseModel):
    booking_id: int
    approver_id: int
    status: str
    comment: Optional[str] = None

class ApprovalCreate(ApprovalBase):
    pass

class ApprovalResponse(ApprovalBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True
