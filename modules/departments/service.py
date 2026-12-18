from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from typing import Dict, Any, List
from modules.departments.repository import DepartmentRepository
from modules.departments.schemas import CreateDepartmentRequest
from common.exceptions import NotFoundException


class DepartmentService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.repository = DepartmentRepository(db)
    
    async def create_department(self, data: CreateDepartmentRequest) -> Dict[str, Any]:
        """Create department"""
        dept_data = {
            "name": data.name,
            "description": data.description,
            "hospital_id": ObjectId(data.hospital_id)
        }
        department = await self.repository.create_department(dept_data)
        return self._to_dict(department)
    
    async def get_department(self, dept_id: str) -> Dict[str, Any]:
        """Get department by ID"""
        dept = await self.repository.get_department_by_id(dept_id)
        if not dept:
            raise NotFoundException("Department not found")
        return self._to_dict(dept)
    
    async def get_departments_by_hospital(self, hospital_id: str) -> List[Dict[str, Any]]:
        """Get departments by hospital"""
        departments = await self.repository.get_departments_by_hospital(hospital_id)
        return [self._to_dict(d) for d in departments]
    
    async def get_all_departments(self) -> List[Dict[str, Any]]:
        """Get all departments"""
        departments = await self.repository.get_all_departments()
        return [self._to_dict(d) for d in departments]
    
    def _to_dict(self, dept: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "id": str(dept["_id"]),
            "name": dept["name"],
            "description": dept.get("description"),
            "hospital_id": str(dept["hospital_id"]),
            "is_active": dept.get("is_active", True),
            "created_at": dept["created_at"].isoformat()
        }
