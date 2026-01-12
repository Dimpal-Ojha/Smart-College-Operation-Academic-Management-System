# backend/app/main.py

# ---------------- FastAPI and Standard Libraries ----------------
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
import logging
import sys

# ---------------- Internal Module Imports ----------------
# Importing internal modules that define models, database, and routers
from . import models, database
from .routers import (
    auth, courses, enrollments, attendance, assignments,
    submissions, hod, grades, users, admin, resources, bookings
)

# ============================================================
#                   LOGGING CONFIGURATION
# ============================================================
# Configure Python's logging to output useful debug information to the console.
# This helps track API requests, database operations, and error messages.
logging.basicConfig(
    level=logging.INFO,  # Log INFO, WARNING, ERROR, and CRITICAL messages
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]  # Print logs to terminal
)
logger = logging.getLogger("college-portal-backend")
logger.info("✅ Logger initialized successfully")

# ============================================================
#                   FASTAPI APPLICATION SETUP
# ============================================================
# Create an instance of FastAPI, which serves as the core app.
# 'title', 'description', and 'version' help in API documentation (Swagger UI).
app = FastAPI(
    title="College Portal API",
    description="Backend API for College Portal — handles authentication, courses, attendance, assignments, and more.",
    version="1.0.0"
)

# ============================================================
#                   CORS CONFIGURATION
# ============================================================
# CORS (Cross-Origin Resource Sharing) allows the frontend (React app)
# to communicate with this FastAPI backend hosted on a different port/domain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",      # Local React frontend (development)
        "http://127.0.0.1:3000"       # Alternative local URL
    ],
    allow_credentials=True,           # Allow sending cookies and tokens
    allow_methods=["*"],              # Allow all HTTP methods (GET, POST, PUT, DELETE)
    allow_headers=["*"],              # Allow all custom headers (Authorization, Content-Type, etc.)
)
logger.info("🌐 CORS middleware configured successfully")

# ============================================================
#                   EXTRA CORS HEADERS (FIX)
# ============================================================
# Some browsers cache CORS headers or block preflight requests inconsistently.
# This middleware ensures Access-Control headers are always returned.
@app.middleware("http")
async def add_cors_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["Access-Control-Allow-Origin"] = "http://localhost:3000"
    response.headers["Access-Control-Allow-Credentials"] = "true"
    response.headers["Access-Control-Allow-Methods"] = "*"
    response.headers["Access-Control-Allow-Headers"] = "*"
    return response

logger.info("🛡️ Custom CORS headers middleware applied to all responses")

# ============================================================
#                   DATABASE TABLE CREATION
# ============================================================
# Automatically create database tables based on SQLAlchemy models
# This only runs if tables don't already exist.
models.Base.metadata.create_all(bind=database.engine)
logger.info("🗄️ Database tables created (if not existing)")

# ============================================================
#                   ROUTER REGISTRATION
# ============================================================
# Each router handles a specific module (auth, courses, assignments, etc.)
# Including them here makes all endpoints available under the main app.
app.include_router(auth.router)          # Authentication (login, register, JWT)
app.include_router(courses.router)       # Course management
app.include_router(enrollments.router)   # Course enrollment endpoints
app.include_router(attendance.router)    # Attendance tracking
app.include_router(assignments.router)   # Assignment CRUD
app.include_router(submissions.router)   # Student submissions
app.include_router(hod.router)           # Head of Department functionalities
app.include_router(grades.router)        # Grading system
app.include_router(users.router)         # User management
app.include_router(admin.router)         # Admin-specific endpoints
app.include_router(resources.router)  # ✅ add this
app.include_router(bookings.router)   # ✅ add this
logger.info("🧩 All routers successfully included into FastAPI app")

# ============================================================
#                   GLOBAL EXCEPTION HANDLER
# ============================================================
# Catches all unhandled exceptions globally.
# Prevents app crashes and provides a consistent error response format.
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Handles any uncaught exceptions and returns a standard JSON error response.
    Logs detailed information for debugging while avoiding sensitive data leaks.
    """
    logger.error(f"❌ Unhandled exception at {request.url}: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "❌ Internal Server Error. Please contact the administrator."}
    )

# ============================================================
#                   ROOT ENDPOINT
# ============================================================
# Simple endpoint to verify the backend is running.
# Useful for health checks or confirming deployment success.
@app.get("/")
def root():
    """
    Root endpoint — confirms that the backend API is live and reachable.
    """
    logger.info("🚀 Root endpoint accessed successfully")
    return {"message": "🚀 Backend is running and ready to serve requests!"}
