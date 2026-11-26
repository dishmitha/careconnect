
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db

from app.models.user import User
from app.models.staff import Staff
from app.models.clinic import Clinic
from app.models.clinic_service import ClinicService
from app.models.service import Service
from app.models.patient import Patient
from app.models.pet import Pet
from app.models.availability import Availability
from app.models.appointment import Appointment
from app.schemas.appointment import AppointmentReschedule


from app.schemas.receptionist import (
    ReceptionistAppointmentCreate,
    ReceptionistAppointmentResponse
)

from app.utils.permissions import require_roles
from app.services.notification_service import create_notification


router = APIRouter(
    prefix="/receptionist",
    tags=["Receptionist Management"]
)


# Book an appointment for an existing patient or pet owner
@router.post(
    "/appointments",
    response_model=ReceptionistAppointmentResponse
)
def receptionist_book_appointment(
    data: ReceptionistAppointmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("receptionist")
    )
):

    # Find receptionist's clinic assignment
    receptionist = db.query(Staff).filter(
        Staff.user_id == current_user.id,
        Staff.staff_type == "receptionist",
        Staff.is_available == True
    ).first()

    if not receptionist:
        raise HTTPException(
            status_code=403,
            detail="Receptionist is not assigned to an active clinic"
        )

    # Receptionist can only book for their assigned clinic
    if data.clinic_id != receptionist.clinic_id:
        raise HTTPException(
            status_code=403,
            detail="You can only book appointments for your assigned clinic"
        )

    clinic = db.query(Clinic).filter(
        Clinic.id == data.clinic_id,
        Clinic.is_active == True
    ).first()

    if not clinic:
        raise HTTPException(
            status_code=404,
            detail="Clinic not found"
        )

    # Validate clinic service
    clinic_service = db.query(ClinicService).filter(
        ClinicService.id == data.clinic_service_id,
        ClinicService.clinic_id == data.clinic_id,
        ClinicService.is_available == True
    ).first()

    if not clinic_service:
        raise HTTPException(
            status_code=404,
            detail="Service is not available at this clinic"
        )

    service = db.query(Service).filter(
        Service.id == clinic_service.service_id,
        Service.is_active == True
    ).first()

    if not service:
        raise HTTPException(
            status_code=404,
            detail="Service not found or inactive"
        )

    # Validate doctor or veterinarian
    staff = db.query(Staff).filter(
        Staff.id == data.staff_id,
        Staff.clinic_id == data.clinic_id,
        Staff.is_available == True
    ).first()

    if not staff:
        raise HTTPException(
            status_code=404,
            detail="Doctor or veterinarian not available"
        )

    # Validate patient or pet
    notification_user_id = None

    if data.patient_id is not None:

        if clinic.clinic_type not in ["human", "both"]:
            raise HTTPException(
                status_code=400,
                detail="This clinic does not provide human healthcare"
            )

        if staff.staff_type != "doctor" or service.service_type != "human":
            raise HTTPException(
                status_code=400,
                detail="Select a doctor and a human healthcare service"
            )

        patient = db.query(Patient).filter(
            Patient.id == data.patient_id
        ).first()

        if not patient:
            raise HTTPException(
                status_code=404,
                detail="Patient not found"
            )

        notification_user_id = patient.user_id

    else:

        if clinic.clinic_type not in ["veterinary", "both"]:
            raise HTTPException(
                status_code=400,
                detail="This clinic does not provide veterinary services"
            )

        if staff.staff_type != "veterinarian" or service.service_type != "veterinary":
            raise HTTPException(
                status_code=400,
                detail="Select a veterinarian and a veterinary service"
            )

        pet = db.query(Pet).filter(
            Pet.id == data.pet_id
        ).first()

        if not pet:
            raise HTTPException(
                status_code=404,
                detail="Pet not found"
            )

        notification_user_id = pet.owner_id

    # Validate appointment date
    appointment_date = data.appointment_date

    if appointment_date.tzinfo is None:
        raise HTTPException(
            status_code=400,
            detail="Appointment date must include a timezone"
        )

    if appointment_date <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Cannot book an appointment in the past"
        )

    # Validate staff working hours
    appointment_time = appointment_date.time().replace(tzinfo=None)

    schedule = db.query(Availability).filter(
        Availability.staff_id == staff.id,
        Availability.day_of_week == appointment_date.weekday(),
        Availability.is_available == True,
        Availability.start_time <= appointment_time,
        Availability.end_time > appointment_time
    ).first()

    if not schedule:
        raise HTTPException(
            status_code=400,
            detail="Staff member is not available at this time"
        )

    # Prevent duplicate slot booking
    existing = db.query(Appointment).filter(
        Appointment.staff_id == staff.id,
        Appointment.appointment_date == appointment_date,
        Appointment.status.in_(["pending", "confirmed"])
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="This appointment slot is already booked"
        )

    # Create appointment
    new_appointment = Appointment(
        clinic_id=data.clinic_id,
        clinic_service_id=data.clinic_service_id,
        staff_id=data.staff_id,
        patient_id=data.patient_id,
        pet_id=data.pet_id,
        appointment_date=appointment_date,
        reason=data.reason,
        status="confirmed",
        booking_source="receptionist"
    )

    try:
        db.add(new_appointment)
        db.commit()
        db.refresh(new_appointment)

        create_notification(
            db=db,
            user_id=notification_user_id,
            appointment_id=new_appointment.id,
            message="Your appointment has been booked by the clinic receptionist.",
            notification_type="appointment_booked"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to book appointment"
        )

    return new_appointment

# View appointments for receptionist's clinic
@router.get("/appointments")
def get_clinic_appointments(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("receptionist")
    )
):
    receptionist = db.query(Staff).filter(
        Staff.user_id == current_user.id,
        Staff.staff_type == "receptionist"
    ).first()

    if not receptionist:
        raise HTTPException(
            status_code=403,
            detail="Receptionist is not assigned to a clinic"
        )

    appointments = db.query(Appointment).filter(
        Appointment.clinic_id == receptionist.clinic_id
    ).order_by(
        Appointment.appointment_date.asc()
    ).all()

    return appointments

# Check in a patient or pet for an appointment
@router.patch("/appointments/{appointment_id}/check-in")
def check_in_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("receptionist")
    )
):
    receptionist = db.query(Staff).filter(
        Staff.user_id == current_user.id,
        Staff.staff_type == "receptionist"
    ).first()

    if not receptionist:
        raise HTTPException(
            status_code=403,
            detail="Receptionist is not assigned to a clinic"
        )

    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id,
        Appointment.clinic_id == receptionist.clinic_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found in your clinic"
        )

    if appointment.status not in ["pending", "confirmed"]:
        raise HTTPException(
            status_code=400,
            detail="This appointment cannot be checked in"
        )

    appointment.status = "checked_in"

    db.commit()
    db.refresh(appointment)

    return {
        "message": "Patient checked in successfully",
        "appointment_id": appointment.id,
        "status": appointment.status
    }

from app.schemas.user import UserCreate
from app.schemas.patient import PatientCreate
from app.schemas.pet import PetCreate
from app.services.auth_service import register_user


@router.post("/walk-in/patient")
def register_walk_in_patient(
    user_data: UserCreate,
    patient_data: PatientCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("receptionist")
    )
):
    receptionist = db.query(Staff).filter(
        Staff.user_id == current_user.id,
        Staff.staff_type == "receptionist"
    ).first()

    if not receptionist:
        raise HTTPException(
            status_code=403,
            detail="Receptionist is not assigned to a clinic"
        )

    if user_data.role_name != "patient":
        raise HTTPException(
            status_code=400,
            detail="Role must be patient"
        )

    try:
        new_user = register_user(db, user_data)

        patient = Patient(
            user_id=new_user.id,
            date_of_birth=patient_data.date_of_birth,
            gender=patient_data.gender,
            address=patient_data.address,
            emergency_contact=patient_data.emergency_contact
        )

        db.add(patient)
        db.commit()
        db.refresh(patient)

        return {
            "message": "Walk-in patient registered successfully",
            "user_id": new_user.id,
            "patient_id": patient.id
        }

    except ValueError as error:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to register walk-in patient"
        )
@router.post("/walk-in/pet")
def register_walk_in_pet(
    user_data: UserCreate,
    pet_data: PetCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("receptionist"))
):
    receptionist = db.query(Staff).filter(
        Staff.user_id == current_user.id,
        Staff.staff_type == "receptionist"
    ).first()

    if not receptionist:
        raise HTTPException(
            status_code=403,
            detail="Receptionist is not assigned to a clinic"
        )

    if user_data.role_name != "pet_owner":
        raise HTTPException(
            status_code=400,
            detail="Role must be pet_owner"
        )

    try:
        new_user = register_user(db, user_data)

        pet = Pet(
            owner_id=new_user.id,
            pet_name=pet_data.pet_name,
            species=pet_data.species,
            breed=pet_data.breed,
            gender=pet_data.gender,
            date_of_birth=pet_data.date_of_birth,
            weight=pet_data.weight
        )

        db.add(pet)
        db.commit()
        db.refresh(pet)

        return {
            "message": "Walk-in pet owner and pet registered successfully",
            "user_id": new_user.id,
            "pet_id": pet.id
        }

    except ValueError as error:
        db.rollback()
        raise HTTPException(status_code=400, detail=str(error))

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to register walk-in pet"
        )
@router.patch("/appointments/{appointment_id}/cancel")
def receptionist_cancel_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("receptionist"))
):
    receptionist = db.query(Staff).filter(
        Staff.user_id == current_user.id,
        Staff.staff_type == "receptionist"
    ).first()

    if not receptionist:
        raise HTTPException(
            status_code=403,
            detail="Receptionist is not assigned to a clinic"
        )

    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id,
        Appointment.clinic_id == receptionist.clinic_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found in your clinic"
        )

    if appointment.status not in ["pending", "confirmed"]:
        raise HTTPException(
            status_code=400,
            detail="This appointment cannot be cancelled"
        )

    appointment.status = "cancelled"

    db.commit()
    db.refresh(appointment)

    from app.services.notification_service import create_notification

    recipient_id = (
        appointment.patient.user_id
        if appointment.patient_id
        else appointment.pet.owner_id
    )

    create_notification(
        db,
        recipient_id,
        appointment.id,
        "Your appointment has been cancelled by the receptionist.",
        "appointment_cancelled"
    )

    return {
        "message": "Appointment cancelled successfully",
        "appointment_id": appointment.id,
        "status": appointment.status
    } 
@router.patch("/appointments/{appointment_id}/reschedule")
def receptionist_reschedule_appointment(
    appointment_id: int,
    data: AppointmentReschedule,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("receptionist"))
):
    from datetime import datetime, timezone
    from app.services.notification_service import create_notification

    receptionist = db.query(Staff).filter(
        Staff.user_id == current_user.id,
        Staff.staff_type == "receptionist"
    ).first()

    if not receptionist:
        raise HTTPException(
            status_code=403,
            detail="Receptionist is not assigned to a clinic"
        )

    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id,
        Appointment.clinic_id == receptionist.clinic_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found in your clinic"
        )

    if appointment.status not in ["pending", "confirmed"]:
        raise HTTPException(
            status_code=400,
            detail="This appointment cannot be rescheduled"
        )

    if appointment.is_rescheduled:
        raise HTTPException(
            status_code=400,
            detail="Appointment can only be rescheduled once"
        )

    new_date = data.appointment_date

    if new_date.tzinfo is None:
        raise HTTPException(
            status_code=400,
            detail="Appointment date must include timezone"
        )

    if new_date <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Cannot reschedule to a past date"
        )

    availability = db.query(Availability).filter(
        Availability.staff_id == appointment.staff_id,
        Availability.day_of_week == new_date.weekday(),
        Availability.is_available == True,
        Availability.start_time <= new_date.time().replace(tzinfo=None),
        Availability.end_time > new_date.time().replace(tzinfo=None)
    ).first()

    if not availability:
        raise HTTPException(
            status_code=400,
            detail="Staff member is not available at this time"
        )

    conflict = db.query(Appointment).filter(
        Appointment.staff_id == appointment.staff_id,
        Appointment.appointment_date == new_date,
        Appointment.status.in_(["pending", "confirmed", "checked_in"]),
        Appointment.id != appointment.id
    ).first()

    if conflict:
        raise HTTPException(
            status_code=400,
            detail="This time slot is already booked"
        )

    appointment.appointment_date = new_date
    appointment.is_rescheduled = True

    db.commit()
    db.refresh(appointment)

    recipient_id = (
        appointment.patient.user_id
        if appointment.patient_id
        else appointment.pet.owner_id
    )

    create_notification(
        db,
        recipient_id,
        appointment.id,
        "Your appointment has been rescheduled by the receptionist.",
        "appointment_rescheduled"
    )

    return {
        "message": "Appointment rescheduled successfully",
        "appointment_id": appointment.id,
        "appointment_date": appointment.appointment_date,
        "status": appointment.status
    }   

