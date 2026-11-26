
from sqlalchemy import Column, Integer, ForeignKey, Numeric, Boolean
from sqlalchemy.orm import relationship

from app.database.db import Base


class ClinicService(Base):
    __tablename__ = "clinic_services"

    id = Column(Integer, primary_key=True, index=True)

    clinic_id = Column(
        Integer,
        ForeignKey("clinics.id"),
        nullable=False
    )

    service_id = Column(
        Integer,
        ForeignKey("services.id"),
        nullable=False
    )

    price = Column(Numeric(10, 2), nullable=True)

    is_available = Column(Boolean, default=True)

    clinic = relationship("Clinic")
    service = relationship("Service")
