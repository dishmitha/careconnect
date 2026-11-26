
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from sqlalchemy.sql import func

from app.database.db import Base


class Clinic(Base):
    __tablename__ = "clinics"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    clinic_type = Column(String(30), nullable=False)

    address = Column(String(300), nullable=False)

    city = Column(String(100), nullable=False)

    state = Column(String(100), nullable=False)

    phone = Column(String(15), nullable=False)

    email = Column(String(150), unique=True, nullable=True)

    is_active = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
