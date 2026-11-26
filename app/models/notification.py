
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.database.db import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    appointment_id = Column(
        Integer,
        ForeignKey("appointments.id"),
        nullable=True
    )

    message = Column(Text, nullable=False)

    notification_type = Column(String(30), nullable=False)

    status = Column(String(30), default="pending")

    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User")
    appointment = relationship("Appointment")
