
from sqlalchemy import (
    Column, Integer, String, DateTime, ForeignKey,
    CheckConstraint,Boolean
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.db import Base


class Appointment(Base):
    __tablename__ = "appointments"

    __table_args__ = (
        CheckConstraint(
            """
            (patient_id IS NOT NULL AND pet_id IS NULL)
            OR
            (patient_id IS NULL AND pet_id IS NOT NULL)
            """,
            name="check_patient_or_pet"
        ),
    )

    id = Column(Integer, primary_key=True, index=True)

    clinic_id = Column(
        Integer,
        ForeignKey("clinics.id"),
        nullable=False
    )

    clinic_service_id = Column(
        Integer,
        ForeignKey("clinic_services.id"),
        nullable=False
    )

    staff_id = Column(
        Integer,
        ForeignKey("staff.id"),
        nullable=False
    )

    patient_id = Column(
        Integer,
        ForeignKey("patients.id"),
        nullable=True
    )

    pet_id = Column(
        Integer,
        ForeignKey("pets.id"),
        nullable=True
    )

    appointment_date = Column(
        DateTime(timezone=True),
        nullable=False
    )

    reason = Column(String(300), nullable=True)

    status = Column(String(30), default="pending")
    is_rescheduled = Column(Boolean, default=False, nullable=False)
    booking_source = Column(String(30), default="online")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    clinic = relationship("Clinic")
    clinic_service = relationship("ClinicService")
    staff = relationship("Staff")
    patient = relationship("Patient")
    pet = relationship("Pet")
    
