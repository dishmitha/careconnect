
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class AgentConversationCreate(BaseModel):
    user_id: int
    message: str


class AgentConversationResponse(BaseModel):
    id: int
    user_id: int
    message: str
    response: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)
