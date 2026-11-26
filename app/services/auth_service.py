
from sqlalchemy.orm import Session

from app.models.user import User
from app.models.role import Role
from app.schemas.user import UserCreate
from app.utils.security import get_password_hash


def register_user(db: Session, user_data: UserCreate):

    # Check whether email already exists
    existing_email = db.query(User).filter(
        User.email == user_data.email
    ).first()

    if existing_email:
        raise ValueError("Email already registered")

    # Check whether phone already exists
    existing_phone = db.query(User).filter(
        User.phone == user_data.phone
    ).first()

    if existing_phone:
        raise ValueError("Phone number already registered")

    # Find the requested role
    role = db.query(Role).filter(
        Role.name == user_data.role_name
    ).first()

    if not role:
        raise ValueError("Invalid user role")

    # Create new user
    new_user = User(
        full_name=user_data.full_name,
        email=user_data.email,
        phone=user_data.phone,
        hashed_password=get_password_hash(user_data.password),
        role_id=role.id
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user
