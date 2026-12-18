from pydantic import BaseModel, Field
from typing import Optional


class CreateDepartmentRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=100)
    description: Optional[str] = None
    hospital_id: str


class DepartmentResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    hospital_id: str
    is_active: bool
    created_at: str
