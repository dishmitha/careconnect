
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.user import User
from app.models.staff import Staff
from app.models.appointment import Appointment
from app.utils.permissions import require_roles


router = APIRouter(
    prefix="/doctor",
    tags=["Doctor & Veterinarian Management"]
)


def get_current_staff(db: Session, current_user: User):
    staff = db.query(Staff).filter(
        Staff.user_id == current_user.id,
        Staff.staff_type.in_(["doctor", "veterinarian"])
    ).first()

    if not staff:
        raise HTTPException(
            status_code=404,
            detail="Staff profile not found"
        )

    return staff


def get_staff_appointment(
    db: Session,
    appointment_id: int,
    staff_id: int
):
    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id,
        Appointment.staff_id == staff_id
    ).first()

    if not appointment:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    return appointment


def ensure_appointment_date_reached(appointment: Appointment):
    now = datetime.now(timezone.utc)
    appointment_date = appointment.appointment_date

    if appointment_date.tzinfo is None:
        appointment_date = appointment_date.replace(tzinfo=timezone.utc)

    if appointment_date > now:
        raise HTTPException(
            status_code=400,
            detail="Future appointments cannot be updated"
        )


# View appointments assigned to the logged-in doctor/veterinarian
@router.get("/appointments")
def get_staff_appointments(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("doctor", "veterinarian")
    )
):
    staff = get_current_staff(db, current_user)

    appointments = db.query(Appointment).filter(
        Appointment.staff_id == staff.id
    ).order_by(
        Appointment.appointment_date.asc()
    ).all()

    return appointments


# Mark an appointment as completed
@router.patch("/appointments/{appointment_id}/complete")
def complete_appointment(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("doctor", "veterinarian")
    )
):
    staff = get_current_staff(db, current_user)

    appointment = get_staff_appointment(
        db, appointment_id, staff.id
    )

    if appointment.status not in ["confirmed", "checked_in"]:
        raise HTTPException(
            status_code=400,
            detail="This appointment cannot be marked as completed"
        )

    ensure_appointment_date_reached(appointment)

    appointment.status = "completed"

    db.commit()
    db.refresh(appointment)

    return {
        "message": "Appointment marked as completed",
        "appointment_id": appointment.id,
        "status": appointment.status
    }


# Mark an appointment as no-show
@router.patch("/appointments/{appointment_id}/no-show")
def mark_no_show(
    appointment_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("doctor", "veterinarian")
    )
):
    staff = get_current_staff(db, current_user)

    appointment = get_staff_appointment(
        db, appointment_id, staff.id
    )

    if appointment.status not in ["confirmed", "checked_in"]:
        raise HTTPException(
            status_code=400,
            detail="This appointment cannot be marked as no-show"
        )

    ensure_appointment_date_reached(appointment)

    appointment.status = "no_show"

    db.commit()
    db.refresh(appointment)

    return {
        "message": "Appointment marked as no-show",
        "appointment_id": appointment.id,
        "status": appointment.status
    }
