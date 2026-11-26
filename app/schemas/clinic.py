
from pydantic import BaseModel, ConfigDict
from typing import Optional


class ClinicCreate(BaseModel):
    name: str
    clinic_type: str
    address: str
    city: str
    state: str
    phone: str
    email: Optional[str] = None


class ClinicResponse(BaseModel):
    id: int
    name: str
    clinic_type: str
    address: str
    city: str
    state: str
    phone: str
    email: Optional[str] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
