
from sqlalchemy import Column, Integer, String, Text, Boolean
from app.database.db import Base


class Service(Base):
    __tablename__ = "services"

    id = Column(Integer, primary_key=True, index=True)

    name = Column(String(150), nullable=False)

    service_type = Column(String(30), nullable=False)

    description = Column(Text, nullable=True)

    is_active = Column(Boolean, default=True)
