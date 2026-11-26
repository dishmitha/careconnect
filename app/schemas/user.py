
from pydantic import BaseModel, EmailStr, ConfigDict
from typing import Literal


class UserCreate(BaseModel):
    full_name: str
    email: EmailStr
    phone: str
    password: str
    role_name: Literal["patient", "pet_owner"]


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: EmailStr
    phone: str
    role_id: int
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
