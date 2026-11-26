
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.clinic import Clinic
from app.schemas.clinic import ClinicCreate, ClinicResponse
from app.models.user import User
from app.utils.permissions import require_roles


router = APIRouter(
    prefix="/clinics",
    tags=["Clinics"]
)


# Add a new clinic (Admin only)
@router.post("/", response_model=ClinicResponse)
def create_clinic(
    clinic_data: ClinicCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    existing_clinic = db.query(Clinic).filter(
        Clinic.email == clinic_data.email
    ).first() if clinic_data.email else None

    if existing_clinic:
        raise HTTPException(
            status_code=400,
            detail="Clinic email already registered"
        )

    new_clinic = Clinic(**clinic_data.model_dump())

    db.add(new_clinic)
    db.commit()
    db.refresh(new_clinic)

    return new_clinic


# View all active clinics (Public)
@router.get("/", response_model=list[ClinicResponse])
def get_clinics(db: Session = Depends(get_db)):
    return db.query(Clinic).filter(
        Clinic.is_active == True
    ).all()


# View a specific clinic (Public)
@router.get("/{clinic_id}", response_model=ClinicResponse)
def get_clinic(
    clinic_id: int,
    db: Session = Depends(get_db)
):
    clinic = db.query(Clinic).filter(
        Clinic.id == clinic_id,
        Clinic.is_active == True
    ).first()

    if not clinic:
        raise HTTPException(
            status_code=404,
            detail="Clinic not found"
        )

    return clinic
