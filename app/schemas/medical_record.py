
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class MedicalRecordCreate(BaseModel):
    patient_id: int
    appointment_id: Optional[int] = None
    symptoms: Optional[str] = None
    diagnosis: str
    treatment: Optional[str] = None
    prescription: Optional[str] = None
    notes: Optional[str] = None


class MedicalRecordResponse(BaseModel):
    id: int
    patient_id: int
    doctor_id: int
    appointment_id: Optional[int] = None
    symptoms: Optional[str] = None
    diagnosis: str
    treatment: Optional[str] = None
    prescription: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
