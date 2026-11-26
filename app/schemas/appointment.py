
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class AppointmentCreate(BaseModel):
    clinic_id: int
    clinic_service_id: int
    staff_id: int
    pet_id: Optional[int] = None
    appointment_date: datetime
    reason: Optional[str] = None


class AppointmentResponse(BaseModel):
    id: int
    clinic_id: int
    clinic_service_id: int
    staff_id: int
    patient_id: Optional[int] = None
    pet_id: Optional[int] = None
    appointment_date: datetime
    reason: Optional[str] = None
    status: Optional[str] = None
    is_rescheduled: bool
    booking_source: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class AppointmentReschedule(BaseModel):
    appointment_date: datetime
