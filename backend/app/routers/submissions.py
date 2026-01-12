# -----------------------------------------------------------
# app/routers/submissions.py
# Standalone FastAPI Router for managing student submissions
# -----------------------------------------------------------

from fastapi import APIRouter, HTTPException, status, Depends
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session

# If you're not using a real database, you can comment out below
# from .. import database
# get_db = database.get_db

router = APIRouter(prefix="/submissions", tags=["Submissions"])

# ===========================================================
# 📦 In-Memory Data (you can replace with DB)
# ===========================================================
assignments = [
    {"id": 1, "title": "AI Assignment"},
    {"id": 2, "title": "Web Development Project"},
    {"id": 3, "title": "Data Structures Task"},
]

submissions = []


# ===========================================================
# 🧩 Schemas
# ===========================================================
class SubmissionCreate(BaseModel):
    assignment_id: int
    student_name: str
    description: str


class SubmissionResponse(BaseModel):
    id: int
    assignment_title: str
    student_name: str
    description: str
    status: str
    submitted_at: datetime


# ===========================================================
# 1️⃣ Get All Assignments
# ===========================================================
@router.get("/assignments", response_model=List[dict])
def get_assignments():
    return assignments


# ===========================================================
# 2️⃣ Create Submission
# ===========================================================
@router.post("/", response_model=SubmissionResponse)
def create_submission(submission: SubmissionCreate):
    assignment = next((a for a in assignments if a["id"] == submission.assignment_id), None)
    if not assignment:
        raise HTTPException(status_code=404, detail="Assignment not found")

    submission_data = {
        "id": len(submissions) + 1,
        "assignment_title": assignment["title"],
        "student_name": submission.student_name,
        "description": submission.description,
        "status": "Submitted",
        "submitted_at": datetime.now(),
    }

    submissions.append(submission_data)
    return submission_data


# ===========================================================
# 3️⃣ Get All Submissions
# ===========================================================
@router.get("/", response_model=List[SubmissionResponse])
def get_submissions():
    return submissions


# ===========================================================
# 4️⃣ Get Pending Assignments for a Student
# ===========================================================
@router.get("/pending", response_model=List[dict])
def get_pending_assignments(student_name: Optional[str] = None):
    if not student_name:
        raise HTTPException(status_code=400, detail="Student name is required")

    submitted_titles = [s["assignment_title"] for s in submissions if s["student_name"] == student_name]
    pending = [a for a in assignments if a["title"] not in submitted_titles]
    return pending


# ===========================================================
# 5️⃣ Delete Submission
# ===========================================================
@router.delete("/{submission_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_submission(submission_id: int):
    global submissions
    for sub in submissions:
        if sub["id"] == submission_id:
            submissions = [s for s in submissions if s["id"] != submission_id]
            return
    raise HTTPException(status_code=404, detail="Submission not found")
