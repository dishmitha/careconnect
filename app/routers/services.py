
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.service import Service
from app.models.clinic_service import ClinicService
from app.models.clinic import Clinic
from app.schemas.service import ServiceCreate, ServiceResponse
from app.schemas.clinic_service import (
    ClinicServiceCreate,
    ClinicServiceResponse
)
from app.models.user import User
from app.utils.permissions import require_roles


router = APIRouter(
    prefix="/services",
    tags=["Services"]
)


# Create a service (Admin only)
@router.post("/", response_model=ServiceResponse)
def create_service(
    service_data: ServiceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    new_service = Service(**service_data.model_dump())

    db.add(new_service)
    db.commit()
    db.refresh(new_service)

    return new_service


# View all active services (Public)
@router.get("/", response_model=list[ServiceResponse])
def get_services(db: Session = Depends(get_db)):
    return db.query(Service).filter(
        Service.is_active == True
    ).all()


# Add a service to a clinic (Admin only)
@router.post("/clinic", response_model=ClinicServiceResponse)
def add_service_to_clinic(
    data: ClinicServiceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    clinic = db.query(Clinic).filter(
        Clinic.id == data.clinic_id,
        Clinic.is_active == True
    ).first()

    if not clinic:
        raise HTTPException(
            status_code=404,
            detail="Clinic not found"
        )

    service = db.query(Service).filter(
        Service.id == data.service_id,
        Service.is_active == True
    ).first()

    if not service:
        raise HTTPException(
            status_code=404,
            detail="Service not found"
        )

    existing = db.query(ClinicService).filter(
        ClinicService.clinic_id == data.clinic_id,
        ClinicService.service_id == data.service_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="Service already added to this clinic"
        )

    clinic_service = ClinicService(**data.model_dump())

    db.add(clinic_service)
    db.commit()
    db.refresh(clinic_service)

    return clinic_service


# View services offered by a specific clinic (Public)
@router.get("/clinic/{clinic_id}")
def get_clinic_services(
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

    results = db.query(
        ClinicService,
        Service
    ).join(
        Service,
        ClinicService.service_id == Service.id
    ).filter(
        ClinicService.clinic_id == clinic_id,
        ClinicService.is_available == True,
        Service.is_active == True
    ).all()

    return [
        {
            "clinic_service_id": clinic_service.id,
            "service_id": service.id,
            "service_name": service.name,
            "service_type": service.service_type,
            "description": service.description,
            "price": clinic_service.price
        }
        for clinic_service, service in results
    ]
