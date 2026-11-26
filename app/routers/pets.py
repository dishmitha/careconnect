
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.pet import Pet
from app.models.user import User
from app.schemas.pet import PetCreate, PetResponse
from app.utils.permissions import require_roles


router = APIRouter(
    prefix="/pets",
    tags=["Pet Management"]
)


# Register a pet
@router.post("/", response_model=PetResponse)
def create_pet(
    pet_data: PetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("pet_owner"))
):
    new_pet = Pet(
        owner_id=current_user.id,
        pet_name=pet_data.pet_name,
        species=pet_data.species,
        breed=pet_data.breed,
        gender=pet_data.gender,
        date_of_birth=pet_data.date_of_birth,
        weight=pet_data.weight
    )

    db.add(new_pet)
    db.commit()
    db.refresh(new_pet)

    return new_pet


# View all pets belonging to the logged-in owner
@router.get("/me", response_model=list[PetResponse])
def get_my_pets(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("pet_owner"))
):
    return db.query(Pet).filter(
        Pet.owner_id == current_user.id
    ).all()
