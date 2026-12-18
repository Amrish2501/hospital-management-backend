from motor.motor_asyncio import AsyncIOMotorDatabase
from typing import Dict, Any, List
from datetime import datetime
from modules.hospitals.repository import HospitalRepository
from modules.hospitals.schemas import CreateHospitalRequest
from common.exceptions import NotFoundException, ConflictException
from core.security import hash_password


class HospitalService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.repository = HospitalRepository(db)
        self.db = db
    
    async def create_hospital(self, data: CreateHospitalRequest) -> Dict[str, Any]:
        """Create hospital with auto-generated Super Admin account"""
        # Check if admin email already exists
        existing_user = await self.db.users.find_one({"email": data.admin_email})
        if existing_user:
            raise ConflictException("Admin email already registered")
        
        # Create hospital
        hospital_data = data.model_dump(exclude={'admin_email'})
        hospital = await self.repository.create_hospital(hospital_data)
        
        # Generate password: FirstWordOfHospitalName@2024
        # Example: "City General Hospital" → "City@2024"
        first_word = hospital["name"].split()[0]
        generated_password = f"{first_word}@2024"
        
        # Create Super Admin account for this hospital
        admin_name = f"{hospital['name']} Admin"
        admin_data = {
            "full_name": admin_name,
            "email": data.admin_email,
            "phone": hospital["phone"],
            "password": hash_password(generated_password),
            "role": "SUPER_ADMIN",
            "hospital_id": hospital["_id"],
            "is_active": True,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow()
        }
        
        await self.db.users.insert_one(admin_data)
        
        # Return hospital with admin credentials
        return {
            "hospital": self._to_dict(hospital),
            "admin_email": data.admin_email,
            "admin_password": generated_password,  # Return plain password (only once!)
            "admin_name": admin_name
        }
    
    async def get_hospital(self, hospital_id: str) -> Dict[str, Any]:
        """Get hospital by ID"""
        hospital = await self.repository.get_hospital_by_id(hospital_id)
        if not hospital:
            raise NotFoundException("Hospital not found")
        return self._to_dict(hospital)
    
    async def get_all_hospitals(self) -> List[Dict[str, Any]]:
        """Get all hospitals"""
        hospitals = await self.repository.get_all_hospitals()
        return [self._to_dict(h) for h in hospitals]
    
    def _to_dict(self, hospital: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "id": str(hospital["_id"]),
            "name": hospital["name"],
            "address": hospital["address"],
            "city": hospital["city"],
            "state": hospital["state"],
            "pincode": hospital["pincode"],
            "phone": hospital["phone"],
            "email": hospital.get("email"),
            "description": hospital.get("description"),
            "is_active": hospital.get("is_active", True),
            "created_at": hospital["created_at"].isoformat()
        }
