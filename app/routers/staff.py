
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db
from app.models.staff import Staff
from app.models.user import User
from app.models.role import Role
from app.models.clinic import Clinic
from app.schemas.staff import StaffCreate, StaffResponse
from app.utils.permissions import require_roles


router = APIRouter(
    prefix="/staff",
    tags=["Staff Management"]
)


# Assign an existing user as clinic staff (Admin only)
@router.post("/", response_model=StaffResponse)
def create_staff(
    staff_data: StaffCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin"))
):
    clinic = db.query(Clinic).filter(
        Clinic.id == staff_data.clinic_id,
        Clinic.is_active == True
    ).first()

    if not clinic:
        raise HTTPException(
            status_code=404,
            detail="Clinic not found"
        )

    user = db.query(User).filter(
        User.id == staff_data.user_id,
        User.is_active == True
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    role = db.query(Role).filter(
        Role.id == user.role_id
    ).first()

    if not role or role.name != staff_data.staff_type:
        raise HTTPException(
            status_code=400,
            detail="User role must match staff type"
        )

    existing_staff = db.query(Staff).filter(
        Staff.user_id == staff_data.user_id
    ).first()

    if existing_staff:
        raise HTTPException(
            status_code=400,
            detail="This user is already assigned as staff"
        )

    if staff_data.staff_type not in [
        "doctor", "veterinarian", "receptionist"
    ]:
        raise HTTPException(
            status_code=400,
            detail="Invalid staff type"
        )

    new_staff = Staff(**staff_data.model_dump())

    db.add(new_staff)
    db.commit()
    db.refresh(new_staff)

    return new_staff


# View available staff at a clinic (Public)
@router.get("/clinic/{clinic_id}")
def get_clinic_staff(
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

    staff_members = db.query(Staff).join(
        User,
        Staff.user_id == User.id
    ).filter(
        Staff.clinic_id == clinic_id,
        Staff.is_available == True,
        User.is_active == True
    ).all()

    return [
        {
            "staff_id": member.id,
            "user_id": member.user_id,
            "full_name": member.user.full_name,
            "staff_type": member.staff_type,
            "specialization": member.specialization,
            "qualification": member.qualification,
            "experience_years": member.experience_years
        }
        for member in staff_members
    ]
