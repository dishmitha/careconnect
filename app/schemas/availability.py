
from pydantic import BaseModel, ConfigDict
from datetime import time


class AvailabilityCreate(BaseModel):
    staff_id: int
    day_of_week: int
    start_time: time
    end_time: time
    is_available: bool = True


class AvailabilityResponse(BaseModel):
    id: int
    staff_id: int
    day_of_week: int
    start_time: time
    end_time: time
    is_available: bool

    model_config = ConfigDict(from_attributes=True)
