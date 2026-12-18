from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List

from core.database import get_database
from core.dependencies import require_role
from core.permissions import Role
from common.response import success_response
from modules.hospitals.service import HospitalService
from modules.hospitals.schemas import CreateHospitalRequest, HospitalResponse

router = APIRouter(prefix="/hospitals", tags=["Hospitals"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_hospital(
    data: CreateHospitalRequest,
    current_user: dict = Depends(require_role(Role.DIRECTOR, Role.SUPER_ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Create hospital with auto-generated Super Admin account"""
    service = HospitalService(db)
    result = await service.create_hospital(data)
    return success_response(
        result, 
        "Hospital and Super Admin account created successfully. Save the credentials!"
    )


@router.get("", response_model=List[HospitalResponse])
async def get_hospitals(
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get all hospitals (public)"""
    service = HospitalService(db)
    hospitals = await service.get_all_hospitals()
    return hospitals


@router.get("/{hospital_id}", response_model=HospitalResponse)
async def get_hospital(
    hospital_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get hospital by ID (public)"""
    service = HospitalService(db)
    hospital = await service.get_hospital(hospital_id)
    return hospital
