
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.patient import Patient
from app.models.user import User
from app.schemas.patient import PatientCreate, PatientResponse
from app.utils.dependencies import get_current_user
from app.utils.permissions import require_roles


router = APIRouter(
    prefix="/patients",
    tags=["Patient Management"]
)


# Create patient profile
@router.post("/", response_model=PatientResponse)
def create_patient(
    patient_data: PatientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("patient"))
):
    existing_profile = db.query(Patient).filter(
        Patient.user_id == current_user.id
    ).first()

    if existing_profile:
        raise HTTPException(
            status_code=400,
            detail="Patient profile already exists"
        )

    new_patient = Patient(
        user_id=current_user.id,
        date_of_birth=patient_data.date_of_birth,
        gender=patient_data.gender,
        address=patient_data.address,
        emergency_contact=patient_data.emergency_contact
    )

    db.add(new_patient)
    db.commit()
    db.refresh(new_patient)

    return new_patient


# View own patient profile
@router.get("/me", response_model=PatientResponse)
def get_my_patient_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("patient"))
):
    patient = db.query(Patient).filter(
        Patient.user_id == current_user.id
    ).first()

    if not patient:
        raise HTTPException(
            status_code=404,
            detail="Patient profile not found"
        )

    return patient
