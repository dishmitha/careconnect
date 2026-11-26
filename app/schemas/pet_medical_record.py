
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class PetMedicalRecordCreate(BaseModel):
    pet_id: int
    appointment_id: Optional[int] = None
    symptoms: Optional[str] = None
    diagnosis: str
    treatment: Optional[str] = None
    vaccination_details: Optional[str] = None
    notes: Optional[str] = None


class PetMedicalRecordResponse(BaseModel):
    id: int
    pet_id: int
    veterinarian_id: int
    appointment_id: Optional[int] = None
    symptoms: Optional[str] = None
    diagnosis: str
    treatment: Optional[str] = None
    vaccination_details: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
