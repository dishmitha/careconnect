
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class NotificationCreate(BaseModel):
    user_id: int
    appointment_id: Optional[int] = None
    message: str
    notification_type: str


class NotificationResponse(BaseModel):
    id: int
    user_id: int
    appointment_id: Optional[int] = None
    message: str
    notification_type: str
    status: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
