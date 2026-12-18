from motor.motor_asyncio import AsyncIOMotorDatabase
from bson import ObjectId
from datetime import datetime
from typing import Optional, Dict, Any, List


class AppointmentRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.db = db
    
    async def create_appointment(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Create appointment with conflict prevention"""
        data["created_at"] = datetime.utcnow()
        data["updated_at"] = datetime.utcnow()
        
        try:
            result = await self.db.appointments.insert_one(data)
            data["_id"] = result.inserted_id
            return data
        except Exception as e:
            # Duplicate key error means slot already booked
            if "duplicate key" in str(e).lower():
                return None
            raise
    
    async def get_appointment_by_id(self, appointment_id: str) -> Optional[Dict[str, Any]]:
        """Get appointment by ID"""
        return await self.db.appointments.find_one({"_id": ObjectId(appointment_id)})
    
    async def check_slot_availability(
        self, 
        doctor_id: str, 
        appointment_date: str, 
        start_time: str
    ) -> bool:
        """Check if slot is available"""
        existing = await self.db.appointments.find_one({
            "doctor_id": ObjectId(doctor_id),
            "appointment_date": appointment_date,
            "start_time": start_time,
            "status": {"$in": ["PENDING", "CONFIRMED"]}
        })
        return existing is None
    
    async def get_patient_appointments(self, patient_id: str) -> List[Dict[str, Any]]:
        """Get patient's appointments"""
        cursor = self.db.appointments.find({
            "patient_id": ObjectId(patient_id)
        }).sort("appointment_date", -1)
        return await cursor.to_list(length=100)
    
    async def get_doctor_appointments(self, doctor_id: str) -> List[Dict[str, Any]]:
        """Get doctor's appointments"""
        cursor = self.db.appointments.find({
            "doctor_id": ObjectId(doctor_id)
        }).sort("appointment_date", -1)
        return await cursor.to_list(length=100)
    
    async def update_appointment_status(self, appointment_id: str, status: str) -> bool:
        """Update appointment status"""
        result = await self.db.appointments.update_one(
            {"_id": ObjectId(appointment_id)},
            {
                "$set": {
                    "status": status,
                    "updated_at": datetime.utcnow()
                }
            }
        )
        return result.modified_count > 0
    
    async def get_appointment_with_details(self, appointment_id: str) -> Optional[Dict[str, Any]]:
        """Get appointment with doctor and patient details"""
        pipeline = [
            {"$match": {"_id": ObjectId(appointment_id)}},
            {
                "$lookup": {
                    "from": "doctors",
                    "localField": "doctor_id",
                    "foreignField": "_id",
                    "as": "doctor"
                }
            },
            {"$unwind": "$doctor"},
            {
                "$lookup": {
                    "from": "users",
                    "localField": "doctor.user_id",
                    "foreignField": "_id",
                    "as": "doctor_user"
                }
            },
            {"$unwind": "$doctor_user"},
            {
                "$lookup": {
                    "from": "patients",
                    "localField": "patient_id",
                    "foreignField": "_id",
                    "as": "patient"
                }
            },
            {"$unwind": "$patient"},
            {
                "$lookup": {
                    "from": "users",
                    "localField": "patient.user_id",
                    "foreignField": "_id",
                    "as": "patient_user"
                }
            },
            {"$unwind": "$patient_user"}
        ]
        
        cursor = self.db.appointments.aggregate(pipeline)
        appointments = await cursor.to_list(length=1)
        return appointments[0] if appointments else None
