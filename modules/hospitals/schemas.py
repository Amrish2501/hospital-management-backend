from pydantic import BaseModel, Field, EmailStr
from typing import Optional


class CreateHospitalRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=200)
    address: str
    city: str
    state: str
    pincode: str
    phone: str
    email: Optional[str] = None
    description: Optional[str] = None
    admin_email: EmailStr  # Email for hospital admin account


class HospitalResponse(BaseModel):
    id: str
    name: str
    address: str
    city: str
    state: str
    pincode: str
    phone: str
    email: Optional[str]
    description: Optional[str]
    is_active: bool
    created_at: str


class HospitalWithAdminResponse(BaseModel):
    hospital: HospitalResponse
    admin_email: str
    admin_password: str  # Return generated password
    admin_name: str
