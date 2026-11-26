
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.user import User
from app.models.staff import Staff
from app.models.patient import Patient
from app.models.pet import Pet
from app.models.appointment import Appointment
from app.models.medical_record import MedicalRecord
from app.models.pet_medical_record import PetMedicalRecord

from app.schemas.medical_record import (
    MedicalRecordCreate,
    MedicalRecordResponse
)
from app.schemas.pet_medical_record import (
    PetMedicalRecordCreate,
    PetMedicalRecordResponse
)

from app.utils.permissions import require_roles

router = APIRouter(
    prefix="/medical-records",
    tags=["Medical Records"]
)


# Create a human patient medical record
@router.post("/patient", response_model=MedicalRecordResponse)
def create_patient_medical_record(
    data: MedicalRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("doctor"))
):
    staff = db.query(Staff).filter(
        Staff.user_id == current_user.id,
        Staff.staff_type == "doctor"
    ).first()

    if not staff:
        raise HTTPException(status_code=403, detail="Doctor profile not found")

    patient = db.query(Patient).filter(
        Patient.id == data.patient_id
    ).first()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")

    if not data.appointment_id:
        raise HTTPException(
            status_code=400,
            detail="An appointment ID is required"
        )

    appointment = db.query(Appointment).filter(
        Appointment.id == data.appointment_id,
        Appointment.staff_id == staff.id,
        Appointment.patient_id == data.patient_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=403,
            detail="Appointment does not belong to this doctor and patient"
        )

    if appointment.status not in ["checked_in", "completed"]:
        raise HTTPException(
            status_code=400,
            detail="Medical record can only be created for a checked-in or completed appointment"
        )

    record = MedicalRecord(
        patient_id=data.patient_id,
        doctor_id=staff.id,
        appointment_id=data.appointment_id,
        symptoms=data.symptoms,
        diagnosis=data.diagnosis,
        treatment=data.treatment,
        prescription=data.prescription,
        notes=data.notes
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


# Create a veterinary medical record
@router.post("/pet", response_model=PetMedicalRecordResponse)
def create_pet_medical_record(
    data: PetMedicalRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("veterinarian"))
):
    staff = db.query(Staff).filter(
        Staff.user_id == current_user.id,
        Staff.staff_type == "veterinarian"
    ).first()

    if not staff:
        raise HTTPException(
            status_code=403,
            detail="Veterinarian profile not found"
        )

    pet = db.query(Pet).filter(
        Pet.id == data.pet_id
    ).first()

    if not pet:
        raise HTTPException(status_code=404, detail="Pet not found")

    if not data.appointment_id:
        raise HTTPException(
            status_code=400,
            detail="An appointment ID is required"
        )

    appointment = db.query(Appointment).filter(
        Appointment.id == data.appointment_id,
        Appointment.staff_id == staff.id,
        Appointment.pet_id == data.pet_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=403,
            detail="Appointment does not belong to this veterinarian and pet"
        )

    if appointment.status not in ["checked_in", "completed"]:
        raise HTTPException(
            status_code=400,
            detail="Medical record can only be created for a checked-in or completed appointment"
        )

    record = PetMedicalRecord(
        pet_id=data.pet_id,
        veterinarian_id=staff.id,
        appointment_id=data.appointment_id,
        symptoms=data.symptoms,
        diagnosis=data.diagnosis,
        treatment=data.treatment,
        vaccination_details=data.vaccination_details,
        notes=data.notes
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return record


# Patient views their own medical records
@router.get("/patient/me", response_model=list[MedicalRecordResponse])
def get_my_medical_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("patient"))
):
    patient = db.query(Patient).filter(
        Patient.user_id == current_user.id
    ).first()

    if not patient:
        raise HTTPException(status_code=404, detail="Patient profile not found")

    return db.query(MedicalRecord).filter(
        MedicalRecord.patient_id == patient.id
    ).order_by(MedicalRecord.created_at.desc()).all()


# Pet owner views their pets' medical records
@router.get("/pet/me", response_model=list[PetMedicalRecordResponse])
def get_my_pet_medical_records(
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("pet_owner"))
):
    pets = db.query(Pet).filter(
        Pet.owner_id == current_user.id
    ).all()

    pet_ids = [pet.id for pet in pets]

    if not pet_ids:
        return []

    return db.query(PetMedicalRecord).filter(
        PetMedicalRecord.pet_id.in_(pet_ids)
    ).order_by(PetMedicalRecord.created_at.desc()).all()
