from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(
    prefix="/bookings",
    tags=["Bookings"]
)

# Temporary storage (replace with DB later)
bookings = []

class Booking(BaseModel):
    resource_name: str
    booked_by: str
    date: str

@router.get("/")
def get_bookings():
    return bookings

@router.post("/")
def add_booking(booking: Booking):
    bookings.append(booking.dict())
    return {"message": "Booking added", "booking": booking}
