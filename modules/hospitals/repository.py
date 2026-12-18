from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime
from typing import Optional, Dict, Any, List


class HospitalRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
    
    async def create_hospital(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create hospital"""
        data["created_at"] = datetime.utcnow()
        data["updated_at"] = datetime.utcnow()
        data["is_active"] = True
        result = await self.db.hospitals.insert_one(data)
        data["_id"] = result.inserted_id
        return data
    
    async def get_hospital_by_id(self, hospital_id: str) -> Optional[Dict[str, Any]]:
        """Get hospital by ID"""
        return await self.db.hospitals.find_one({"_id": ObjectId(hospital_id)})
    
    async def get_all_hospitals(self) -> List[Dict[str, Any]]:
        """Get all active hospitals"""
        cursor = self.db.hospitals.find({"is_active": True})
        return await cursor.to_list(length=100)
