
from sqlalchemy import Column, Integer, ForeignKey, Text, DateTime, func
from app.database.db import Base


class PetMedicalRecord(Base):
    __tablename__ = "pet_medical_records"

    id = Column(Integer, primary_key=True, index=True)

    pet_id = Column(
        Integer,
        ForeignKey("pets.id"),
        nullable=False
    )

    veterinarian_id = Column(
        Integer,
        ForeignKey("staff.id"),
        nullable=False
    )

    appointment_id = Column(
        Integer,
        ForeignKey("appointments.id"),
        nullable=True
    )

    symptoms = Column(Text, nullable=True)
    diagnosis = Column(Text, nullable=False)
    treatment = Column(Text, nullable=True)
    vaccination_details = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
