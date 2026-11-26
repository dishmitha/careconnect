
from pydantic import BaseModel, ConfigDict
from typing import Optional


class ServiceCreate(BaseModel):
    name: str
    service_type: str
    description: Optional[str] = None


class ServiceResponse(BaseModel):
    id: int
    name: str
    service_type: str
    description: Optional[str] = None
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
