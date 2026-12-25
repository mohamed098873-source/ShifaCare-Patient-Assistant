from datetime import datetime

from pydantic import BaseModel, Field


class BookingRequest(BaseModel):
    doctor_id: int
    patient_name: str = Field(min_length=2, max_length=150)
    patient_phone: str = Field(min_length=8, max_length=30)
    start_at: datetime
    end_at: datetime


class CancelBookingRequest(BaseModel):
    appointment_id: int
    patient_phone: str


class RescheduleBookingRequest(BaseModel):
    appointment_id: int
    patient_phone: str
    new_start_at: datetime
    new_end_at: datetime