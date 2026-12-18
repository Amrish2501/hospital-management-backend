from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime
from typing import Optional, Dict, Any, List


class DoctorRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
    
    async def get_doctor_by_user_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get doctor by user ID"""
        return await self.db.doctors.find_one({"user_id": ObjectId(user_id)})
    
    async def get_doctor_by_id(self, doctor_id: str) -> Optional[Dict[str, Any]]:
        """Get doctor by ID"""
        return await self.db.doctors.find_one({"_id": ObjectId(doctor_id)})
    
    async def update_doctor_profile(self, doctor_id: str, data: Dict[str, Any]) -> bool:
        """Update doctor profile"""
        data["updated_at"] = datetime.utcnow()
        result = await self.db.doctors.update_one(
            {"_id": ObjectId(doctor_id)},
            {"$set": data}
        )
        return result.modified_count > 0
    
    async def search_doctors(
        self, 
        hospital_id: Optional[str] = None,
        department_id: Optional[str] = None,
        specialization: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Search doctors"""
        filter_query = {"is_active": True}
        
        if hospital_id:
            filter_query["hospital_id"] = ObjectId(hospital_id)
        if department_id:
            filter_query["department_id"] = ObjectId(department_id)
        if specialization:
            filter_query["specialization"] = {"$regex": specialization, "$options": "i"}
        
        cursor = self.db.doctors.find(filter_query)
        return await cursor.to_list(length=100)
    
    async def get_doctor_with_user(self, doctor_id: str) -> Optional[Dict[str, Any]]:
        """Get doctor with user details"""
        pipeline = [
            {"$match": {"_id": ObjectId(doctor_id)}},
            {
                "$lookup": {
                    "from": "users",
                    "localField": "user_id",
                    "foreignField": "_id",
                    "as": "user"
                }
            },
            {"$unwind": "$user"}
        ]
        cursor = self.db.doctors.aggregate(pipeline)
        doctors = await cursor.to_list(length=1)
        return doctors[0] if doctors else None
