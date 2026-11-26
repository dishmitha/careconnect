
from pydantic import BaseModel, ConfigDict
from typing import Optional


class StaffCreate(BaseModel):
    user_id: int
    clinic_id: int
    staff_type: str
    specialization: Optional[str] = None
    qualification: Optional[str] = None
    experience_years: int = 0


class StaffResponse(BaseModel):
    id: int
    user_id: int
    clinic_id: int
    staff_type: str
    specialization: Optional[str] = None
    qualification: Optional[str] = None
    experience_years: int
    is_available: bool

    model_config = ConfigDict(from_attributes=True)
