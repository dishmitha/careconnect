
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.availability import Availability
from app.models.staff import Staff
from app.models.user import User
from app.schemas.availability import (
    AvailabilityCreate,
    AvailabilityResponse
)
from app.utils.permissions import require_roles


router = APIRouter(
    prefix="/availability",
    tags=["Staff Availability"]
)


# Add staff working hours (Admin only)
@router.post("/", response_model=AvailabilityResponse)
def create_availability(
    data: AvailabilityCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    staff = db.query(Staff).filter(
        Staff.id == data.staff_id
    ).first()

    if not staff:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found"
        )

    if data.day_of_week not in range(7):
        raise HTTPException(
            status_code=400,
            detail="Day of week must be between 0 and 6"
        )

    if data.start_time >= data.end_time:
        raise HTTPException(
            status_code=400,
            detail="End time must be later than start time"
        )

    availability = Availability(**data.model_dump())

    db.add(availability)
    db.commit()
    db.refresh(availability)

    return availability


# View staff working hours (Public)
@router.get("/staff/{staff_id}", response_model=list[AvailabilityResponse])
def get_staff_availability(
    staff_id: int,
    db: Session = Depends(get_db)
):
    staff = db.query(Staff).filter(
        Staff.id == staff_id
    ).first()

    if not staff:
        raise HTTPException(
            status_code=404,
            detail="Staff member not found"
        )

    return db.query(Availability).filter(
        Availability.staff_id == staff_id
    ).order_by(
        Availability.day_of_week
    ).all()
