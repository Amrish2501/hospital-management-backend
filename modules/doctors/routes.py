from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Optional

from core.database import get_database
from core.dependencies import get_current_user, require_role
from core.permissions import Role
from common.response import success_response
from modules.doctors.service import DoctorService
from modules.doctors.schemas import (
    DoctorProfileResponse,
    UpdateDoctorProfileRequest,
    DoctorSearchResponse
)

router = APIRouter(prefix="/doctors", tags=["Doctors"])


@router.get("/search", response_model=DoctorSearchResponse)
async def search_doctors(
    hospital_id: Optional[str] = Query(None),
    department_id: Optional[str] = Query(None),
    specialization: Optional[str] = Query(None),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Search doctors (public)"""
    service = DoctorService(db)
    result = await service.search_doctors(hospital_id, department_id, specialization)
    return result


@router.get("/me", response_model=DoctorProfileResponse)
async def get_my_doctor_profile(
    current_user: dict = Depends(require_role(Role.DOCTOR)),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get current doctor's profile"""
    service = DoctorService(db)
    doctor = await service.get_doctor_by_user_id(str(current_user["_id"]))
    return doctor


@router.get("/{doctor_id}", response_model=DoctorProfileResponse)
async def get_doctor_profile(
    doctor_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get doctor profile by ID (public)"""
    service = DoctorService(db)
    doctor = await service.get_doctor_profile(doctor_id)
    return doctor


@router.put("/{doctor_id}")
async def update_doctor_profile(
    doctor_id: str,
    data: UpdateDoctorProfileRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Update doctor profile"""
    service = DoctorService(db)
    doctor = await service.update_doctor_profile(doctor_id, data, current_user)
    return success_response(doctor, "Doctor profile updated successfully")
