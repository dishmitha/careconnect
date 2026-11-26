
from sqlalchemy import Column, Integer, String, ForeignKey, Boolean
from sqlalchemy.orm import relationship

from app.database.db import Base


class Staff(Base):
    __tablename__ = "staff"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        unique=True,
        nullable=False
    )

    clinic_id = Column(
        Integer,
        ForeignKey("clinics.id"),
        nullable=False
    )

    staff_type = Column(String(30), nullable=False)

    specialization = Column(String(100), nullable=True)

    qualification = Column(String(150), nullable=True)

    experience_years = Column(Integer, default=0)

    is_available = Column(Boolean, default=True)

    user = relationship("User")

    clinic = relationship("Clinic")
