from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime
from typing import Optional, Dict, Any, List


class DepartmentRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
    
    async def create_department(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create department"""
        data["created_at"] = datetime.utcnow()
        data["updated_at"] = datetime.utcnow()
        data["is_active"] = True
        result = await self.db.departments.insert_one(data)
        data["_id"] = result.inserted_id
        return data
    
    async def get_department_by_id(self, dept_id: str) -> Optional[Dict[str, Any]]:
        """Get department by ID"""
        return await self.db.departments.find_one({"_id": ObjectId(dept_id)})
    
    async def get_departments_by_hospital(self, hospital_id: str) -> List[Dict[str, Any]]:
        """Get departments by hospital"""
        cursor = self.db.departments.find({
            "hospital_id": ObjectId(hospital_id),
            "is_active": True
        })
        return await cursor.to_list(length=100)
    
    async def get_all_departments(self) -> List[Dict[str, Any]]:
        """Get all departments"""
        cursor = self.db.departments.find({"is_active": True})
        return await cursor.to_list(length=100)
