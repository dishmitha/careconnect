
from pydantic import BaseModel, ConfigDict
from typing import Optional


class ClinicServiceCreate(BaseModel):
    clinic_id: int
    service_id: int
    price: Optional[float] = None
    is_available: bool = True


class ClinicServiceResponse(BaseModel):
    id: int
    clinic_id: int
    service_id: int
    price: Optional[float] = None
    is_available: bool

    model_config = ConfigDict(from_attributes=True)
