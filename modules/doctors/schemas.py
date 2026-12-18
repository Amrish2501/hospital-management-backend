from pydantic import BaseModel, Field
from typing import Optional, List


class DoctorProfileResponse(BaseModel):
    id: str
    user_id: str
    full_name: str
    email: str
    phone: Optional[str]
    hospital_id: str
    department_id: Optional[str]
    qualification: Optional[str]
    specialization: Optional[str]
    registration_number: Optional[str]
    consultation_fee: Optional[float]
    experience_years: int
    languages: List[str]
    biography: Optional[str]
    is_active: bool
    created_at: str


class UpdateDoctorProfileRequest(BaseModel):
    qualification: Optional[str] = None
    specialization: Optional[str] = None
    experience_years: Optional[int] = None
    languages: Optional[List[str]] = None
    biography: Optional[str] = None
    consultation_fee: Optional[float] = None


class DoctorSearchResponse(BaseModel):
    doctors: List[DoctorProfileResponse]
    total: int
