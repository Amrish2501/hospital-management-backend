from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List

from core.database import get_database
from core.dependencies import get_current_user, require_role
from core.permissions import Role
from common.response import success_response
from modules.appointments.service import AppointmentService
from modules.appointments.schemas import (
    CreateAppointmentRequest,
    UpdateAppointmentStatusRequest,
    AppointmentResponse
)

router = APIRouter(prefix="/appointments", tags=["Appointments"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_appointment(
    data: CreateAppointmentRequest,
    current_user: dict = Depends(require_role(Role.PATIENT)),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Create appointment (patient only)"""
    service = AppointmentService(db)
    appointment = await service.create_appointment(data, current_user)
    return success_response(appointment, "Appointment booked successfully")


@router.get("/my", response_model=List[AppointmentResponse])
async def get_my_appointments(
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get current user's appointments"""
    service = AppointmentService(db)
    appointments = await service.get_my_appointments(current_user)
    return appointments


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(
    appointment_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get appointment by ID"""
    service = AppointmentService(db)
    appointment = await service.get_appointment(appointment_id)
    return appointment


@router.patch("/{appointment_id}/status")
async def update_appointment_status(
    appointment_id: str,
    data: UpdateAppointmentStatusRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Update appointment status"""
    service = AppointmentService(db)
    appointment = await service.update_appointment_status(appointment_id, data, current_user)
    return success_response(appointment, "Appointment status updated")


@router.post("/{appointment_id}/cancel")
async def cancel_appointment(
    appointment_id: str,
    current_user: dict = Depends(require_role(Role.PATIENT)),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Cancel appointment (patient only)"""
    service = AppointmentService(db)
    appointment = await service.cancel_appointment(appointment_id, current_user)
    return success_response(appointment, "Appointment cancelled successfully")
