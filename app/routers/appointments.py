
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db

from app.models.appointment import Appointment
from app.models.clinic import Clinic
from app.models.clinic_service import ClinicService
from app.models.staff import Staff
from app.models.patient import Patient
from app.models.pet import Pet
from app.models.user import User
from app.models.availability import Availability
from app.models.service import Service

from app.schemas.appointment import (
    AppointmentCreate,
    AppointmentResponse,
    AppointmentReschedule
)

from app.utils.permissions import require_roles
from app.services.notification_service import create_notification


router = APIRouter(
    prefix="/appointments",
    tags=["Appointment Management"]
)


# =====================================================
# 1. CREATE APPOINTMENT
# =====================================================

@router.post("/", response_model=AppointmentResponse)
def create_appointment(
    appointment_data: AppointmentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("patient", "pet_owner")
    )
):

    # Check clinic
    clinic = db.query(Clinic).filter(
        Clinic.id == appointment_data.clinic_id,
        Clinic.is_active == True
    ).first()

    if not clinic:
        raise HTTPException(
            status_code=404,
            detail="Clinic not found"
        )

    # Check clinic service
    clinic_service = db.query(ClinicService).filter(
        ClinicService.id == appointment_data.clinic_service_id,
        ClinicService.clinic_id == appointment_data.clinic_id,
        ClinicService.is_available == True
    ).first()

    if not clinic_service:
        raise HTTPException(
            status_code=404,
            detail="Service not available at this clinic"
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

    # Check staff
    staff = db.query(Staff).filter(
        Staff.id == appointment_data.staff_id,
        Staff.clinic_id == appointment_data.clinic_id,
        Staff.is_available == True
    ).first()

    if not staff:
        raise HTTPException(
            status_code=404,
            detail="Doctor or veterinarian not available at this clinic"
        )

    # Identify patient or pet
    patient_id = None
    pet_id = None

    if current_user.role.name == "patient":

        if clinic.clinic_type not in ["human", "both"]:
            raise HTTPException(
                status_code=400,
                detail="Human patients cannot book at this clinic"
            )

        if staff.staff_type != "doctor":
            raise HTTPException(
                status_code=400,
                detail="Please select a doctor"
            )

        if service.service_type != "human":
            raise HTTPException(
                status_code=400,
                detail="Please select a human healthcare service"
            )

        patient = db.query(Patient).filter(
            Patient.user_id == current_user.id
        ).first()

        if not patient:
            raise HTTPException(
                status_code=404,
                detail="Please create your patient profile first"
            )

        patient_id = patient.id

    elif current_user.role.name == "pet_owner":

        if clinic.clinic_type not in ["veterinary", "both"]:
            raise HTTPException(
                status_code=400,
                detail="Pet owners cannot book at this clinic"
            )

        if staff.staff_type != "veterinarian":
            raise HTTPException(
                status_code=400,
                detail="Please select a veterinarian"
            )

        if service.service_type != "veterinary":
            raise HTTPException(
                status_code=400,
                detail="Please select a veterinary service"
            )

        pet = db.query(Pet).filter(
            Pet.id == appointment_data.pet_id,
            Pet.owner_id == current_user.id
        ).first()

        if not pet:
            raise HTTPException(
                status_code=404,
                detail="Please register your pet first"
            )

        pet_id = pet.id

    # Validate appointment date
    appointment_date = appointment_data.appointment_date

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

    # Check staff working schedule
    appointment_day = appointment_date.weekday()
    appointment_time = appointment_date.time().replace(tzinfo=None)

    schedule = db.query(Availability).filter(
        Availability.staff_id == staff.id,
        Availability.day_of_week == appointment_day,
        Availability.is_available == True,
        Availability.start_time <= appointment_time,
        Availability.end_time > appointment_time
    ).first()

    if not schedule:
        raise HTTPException(
            status_code=400,
            detail="Doctor or veterinarian is not available at this time"
        )

    # Check existing appointment
    existing_appointment = db.query(Appointment).filter(
        Appointment.staff_id == staff.id,
        Appointment.appointment_date == appointment_date,
        Appointment.status.in_(["pending", "confirmed"])
    ).first()

    if existing_appointment:
        raise HTTPException(
            status_code=400,
            detail="This time slot is already booked. Please select another time."
        )

    # Create appointment
    new_appointment = Appointment(
        clinic_id=appointment_data.clinic_id,
        clinic_service_id=appointment_data.clinic_service_id,
        staff_id=appointment_data.staff_id,
        patient_id=patient_id,
        pet_id=pet_id,
        appointment_date=appointment_date,
        reason=appointment_data.reason,
        status="confirmed",
        booking_source="online"
    )

    try:
        db.add(new_appointment)
        db.commit()
        db.refresh(new_appointment)

        # Booking notification
        create_notification(
            db=db,
            user_id=current_user.id,
            appointment_id=new_appointment.id,
            message="Your appointment has been booked successfully.",
            notification_type="appointment_booked"
        )

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create appointment. Please try again."
        )

    return new_appointment


# =====================================================
# 2. VIEW MY APPOINTMENTS
# =====================================================

@router.get("/me", response_model=list[AppointmentResponse])
def get_my_appointments(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("patient", "pet_owner")
    )
):

    if current_user.role.name == "patient":

        patient = db.query(Patient).filter(
            Patient.user_id == current_user.id
        ).first()

        if not patient:
            raise HTTPException(
                status_code=404,
                detail="Patient profile not found"
            )

        appointments = db.query(Appointment).filter(
            Appointment.patient_id == patient.id
        ).all()

    else:

        pets = db.query(Pet).filter(
            Pet.owner_id == current_user.id
        ).all()

        pet_ids = [pet.id for pet in pets]

        appointments = db.query(Appointment).filter(
            Appointment.pet_id.in_(pet_ids)
        ).all()

    return appointments


# =====================================================
# 3. CANCEL APPOINTMENT
# =====================================================

@router.patch("/{appointment_id}/cancel")
def cancel_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("patient", "pet_owner")
    )
):

    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    # Verify ownership
    if current_user.role.name == "patient":

        patient = db.query(Patient).filter(
            Patient.user_id == current_user.id
        ).first()

        if not patient or appointment.patient_id != patient.id:
            raise HTTPException(
                status_code=403,
                detail="You cannot cancel this appointment"
            )

    else:

        pet = db.query(Pet).filter(
            Pet.id == appointment.pet_id,
            Pet.owner_id == current_user.id
        ).first()

        if not pet:
            raise HTTPException(
                status_code=403,
                detail="You cannot cancel this appointment"
            )

    # Check status
    if appointment.status not in ["pending", "confirmed"]:
        raise HTTPException(
            status_code=400,
            detail="This appointment cannot be cancelled"
        )

    appointment.status = "cancelled"
    db.commit()

    # Cancellation notification
    create_notification(
        db=db,
        user_id=current_user.id,
        appointment_id=appointment.id,
        message="Your appointment has been cancelled successfully.",
        notification_type="appointment_cancelled"
    )

    return {
        "message": "Appointment cancelled successfully",
        "appointment_id": appointment.id
    }


# =====================================================
# 4. RESCHEDULE APPOINTMENT (ONLY ONCE)
# =====================================================

@router.patch("/{appointment_id}/reschedule")
def reschedule_appointment(
    appointment_id: int,
    data: AppointmentReschedule,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("patient", "pet_owner")
    )
):

    # Find appointment
    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    # Verify ownership
    if current_user.role.name == "patient":

        patient = db.query(Patient).filter(
            Patient.user_id == current_user.id
        ).first()

        if not patient or appointment.patient_id != patient.id:
            raise HTTPException(
                status_code=403,
                detail="You cannot reschedule this appointment"
            )

    else:

        pet = db.query(Pet).filter(
            Pet.id == appointment.pet_id,
            Pet.owner_id == current_user.id
        ).first()

        if not pet:
            raise HTTPException(
                status_code=403,
                detail="You cannot reschedule this appointment"
            )

    # Check appointment status
    if appointment.status not in ["pending", "confirmed"]:
        raise HTTPException(
            status_code=400,
            detail="Only active appointments can be rescheduled"
        )

    # Check one-time restriction
    if appointment.is_rescheduled:
        raise HTTPException(
            status_code=400,
            detail="This appointment has already been rescheduled once"
        )

    # Validate new date
    new_date = data.appointment_date

    if new_date.tzinfo is None:
        raise HTTPException(
            status_code=400,
            detail="Appointment date must include a timezone"
        )

    if new_date <= datetime.now(timezone.utc):
        raise HTTPException(
            status_code=400,
            detail="Cannot reschedule to a past date"
        )

    # Check staff schedule
    new_time = new_date.time().replace(tzinfo=None)

    schedule = db.query(Availability).filter(
        Availability.staff_id == appointment.staff_id,
        Availability.day_of_week == new_date.weekday(),
        Availability.is_available == True,
        Availability.start_time <= new_time,
        Availability.end_time > new_time
    ).first()

    if not schedule:
        raise HTTPException(
            status_code=400,
            detail="Doctor or veterinarian is not available at this time"
        )

    # Check slot conflict
    existing = db.query(Appointment).filter(
        Appointment.staff_id == appointment.staff_id,
        Appointment.appointment_date == new_date,
        Appointment.status.in_(["pending", "confirmed"]),
        Appointment.id != appointment.id
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="This time slot is already booked"
        )

    # Update appointment
    appointment.appointment_date = new_date
    appointment.is_rescheduled = True

    db.commit()
    db.refresh(appointment)

    # Rescheduling notification
    create_notification(
        db=db,
        user_id=current_user.id,
        appointment_id=appointment.id,
        message="Your appointment has been rescheduled successfully.",
        notification_type="appointment_rescheduled"
    )

    return {
        "message": "Appointment rescheduled successfully",
        "appointment_id": appointment.id,
        "new_appointment_date": appointment.appointment_date,
        "is_rescheduled": appointment.is_rescheduled
    }
