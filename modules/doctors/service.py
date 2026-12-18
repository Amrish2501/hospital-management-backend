from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Dict, Any, List, Optional
from modules.doctors.repository import DoctorRepository
from modules.doctors.schemas import UpdateDoctorProfileRequest
from common.exceptions import NotFoundException, ForbiddenException


class DoctorService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.repository = DoctorRepository(db)
        self.db = db
    
    async def get_doctor_profile(self, doctor_id: str) -> Dict[str, Any]:
        """Get doctor profile with user details"""
        doctor = await self.repository.get_doctor_with_user(doctor_id)
        if not doctor:
            raise NotFoundException("Doctor not found")
        return self._to_dict(doctor)
    
    async def get_doctor_by_user_id(self, user_id: str) -> Dict[str, Any]:
        """Get doctor by user ID"""
        doctor = await self.repository.get_doctor_by_user_id(user_id)
        if not doctor:
            raise NotFoundException("Doctor profile not found")
        
        # Get user details
        user = await self.db.users.find_one({"_id": doctor["user_id"]})
        doctor["user"] = user
        return self._to_dict(doctor)
    
    async def update_doctor_profile(
        self, 
        doctor_id: str, 
        data: UpdateDoctorProfileRequest,
        current_user: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update doctor profile"""
        doctor = await self.repository.get_doctor_by_id(doctor_id)
        if not doctor:
            raise NotFoundException("Doctor not found")
        
        # Check if user is the doctor or admin
        if str(doctor["user_id"]) != str(current_user["_id"]) and current_user["role"] not in ["DIRECTOR", "SUPER_ADMIN", "ADMIN"]:
            raise ForbiddenException("Cannot update other doctor's profile")
        
        update_data = data.model_dump(exclude_none=True)
        await self.repository.update_doctor_profile(doctor_id, update_data)
        
        return await self.get_doctor_profile(doctor_id)
    
    async def search_doctors(
        self,
        hospital_id: Optional[str] = None,
        department_id: Optional[str] = None,
        specialization: Optional[str] = None
    ) -> Dict[str, Any]:
        """Search doctors"""
        doctors = await self.repository.search_doctors(hospital_id, department_id, specialization)
        
        # Get user details for each doctor
        doctor_list = []
        for doctor in doctors:
            user = await self.db.users.find_one({"_id": doctor["user_id"]})
            doctor["user"] = user
            doctor_list.append(self._to_dict(doctor))
        
        return {
            "doctors": doctor_list,
            "total": len(doctor_list)
        }
    
    def _to_dict(self, doctor: Dict[str, Any]) -> Dict[str, Any]:
        user = doctor.get("user", {})
        return {
            "id": str(doctor["_id"]),
            "user_id": str(doctor["user_id"]),
            "full_name": user.get("full_name", ""),
            "email": user.get("email", ""),
            "phone": user.get("phone"),
            "hospital_id": str(doctor["hospital_id"]) if doctor.get("hospital_id") else None,
            "department_id": str(doctor["department_id"]) if doctor.get("department_id") else None,
            "qualification": doctor.get("qualification"),
            "specialization": doctor.get("specialization"),
            "registration_number": doctor.get("registration_number"),
            "consultation_fee": doctor.get("consultation_fee"),
            "experience_years": doctor.get("experience_years", 0),
            "languages": doctor.get("languages", []),
            "biography": doctor.get("biography"),
            "is_active": doctor.get("is_active", True),
            "created_at": doctor["created_at"].isoformat() if doctor.get("created_at") else None
        }
