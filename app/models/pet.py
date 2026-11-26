
from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship

from app.database.db import Base


class Pet(Base):
    __tablename__ = "pets"

    id = Column(Integer, primary_key=True, index=True)

    owner_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    pet_name = Column(String(100), nullable=False)

    species = Column(String(50), nullable=False)

    breed = Column(String(100), nullable=True)

    gender = Column(String(20), nullable=True)

    date_of_birth = Column(Date, nullable=True)

    weight = Column(String(20), nullable=True)

    owner = relationship("User")
