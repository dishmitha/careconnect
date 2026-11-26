
from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import date


class PetCreate(BaseModel):
    pet_name: str
    species: str
    breed: Optional[str] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    weight: Optional[str] = None


class PetResponse(BaseModel):
    id: int
    owner_id: int
    pet_name: str
    species: str
    breed: Optional[str] = None
    gender: Optional[str] = None
    date_of_birth: Optional[date] = None
    weight: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)
