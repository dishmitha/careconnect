
from pydantic import BaseModel, ConfigDict, model_validator
from typing import Optional
from datetime import datetime


class ReceptionistAppointmentCreate(BaseModel):
    clinic_id: int
    clinic_service_id: int
    staff_id: int

    patient_id: Optional[int] = None
    pet_id: Optional[int] = None

    appointment_date: datetime
    reason: Optional[str] = None

    @model_validator(mode="after")
    def validate_patient_or_pet(self):
        if (self.patient_id is None) == (self.pet_id is None):
            raise ValueError(
                "Provide exactly one of patient_id or pet_id"
            )

        return self


class ReceptionistAppointmentResponse(BaseModel):
    id: int
    clinic_id: int
    clinic_service_id: int
    staff_id: int
    patient_id: Optional[int] = None
    pet_id: Optional[int] = None
    appointment_date: datetime
    reason: Optional[str] = None
    status: Optional[str] = None
    booking_source: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
