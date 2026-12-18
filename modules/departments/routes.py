from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import List

from core.database import get_database
from core.dependencies import require_role
from core.permissions import Role
from common.response import success_response
from modules.departments.service import DepartmentService
from modules.departments.schemas import CreateDepartmentRequest, DepartmentResponse

router = APIRouter(prefix="/departments", tags=["Departments"])


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_department(
    data: CreateDepartmentRequest,
    current_user: dict = Depends(require_role(Role.DIRECTOR, Role.SUPER_ADMIN, Role.ADMIN)),
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Create department"""
    service = DepartmentService(db)
    department = await service.create_department(data)
    return success_response(department, "Department created successfully")


@router.get("", response_model=List[DepartmentResponse])
async def get_departments(
    hospital_id: str = None,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get departments (optionally filter by hospital)"""
    service = DepartmentService(db)
    if hospital_id:
        departments = await service.get_departments_by_hospital(hospital_id)
    else:
        departments = await service.get_all_departments()
    return departments


@router.get("/{dept_id}", response_model=DepartmentResponse)
async def get_department(
    dept_id: str,
    db: AsyncIOMotorDatabase = Depends(get_database)
):
    """Get department by ID"""
    service = DepartmentService(db)
    department = await service.get_department(dept_id)
    return department
