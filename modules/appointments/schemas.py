from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, time


class CreateAppointmentRequest(BaseModel):
    doctor_id: str
    appointment_date: str  # YYYY-MM-DD format
    start_time: str  # HH:MM format
    end_time: str  # HH:MM format
    reason: Optional[str] = Field(None, max_length=500)
    symptoms: Optional[str] = Field(None, max_length=1000)


class UpdateAppointmentStatusRequest(BaseModel):
    status: str  # CONFIRMED, REJECTED, CANCELLED, COMPLETED, NO_SHOW


class AppointmentResponse(BaseModel):
    id: str
    doctor_id: str
    doctor_name: str
    patient_id: str
    patient_name: str
    appointment_date: str
    start_time: str
    end_time: str
    status: str
    reason: Optional[str]
    symptoms: Optional[str]
    consultation_fee: Optional[float]
    created_at: str


class DoctorAvailableSlot(BaseModel):
    date: str
    start_time: str
    end_time: str
    is_available: bool
