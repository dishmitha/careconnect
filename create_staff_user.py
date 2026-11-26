
from getpass import getpass

from app.database.db import SessionLocal
from app.models.user import User
from app.models.role import Role
from app.utils.security import get_password_hash


db = SessionLocal()

try:
    full_name = input("Enter staff name: ")
    email = input("Enter staff email: ")
    phone = input("Enter staff phone: ")
    role_name = input(
        "Enter role (doctor/veterinarian/receptionist): "
    ).lower()

    password = getpass("Enter staff password: ")

    if role_name not in [
        "doctor", "veterinarian", "receptionist"
    ]:
        print("Invalid staff role!")

    elif db.query(User).filter(
        (User.email == email) | (User.phone == phone)
    ).first():
        print("Email or phone already registered!")

    else:
        role = db.query(Role).filter(
            Role.name == role_name
        ).first()

        if not role:
            print("Role not found in database!")
        else:
            new_user = User(
                full_name=full_name,
                email=email,
                phone=phone,
                hashed_password=get_password_hash(password),
                role_id=role.id
            )

            db.add(new_user)
            db.commit()
            db.refresh(new_user)

            print("Staff account created successfully!")
            print("Staff User ID:", new_user.id)
            print("Staff Role:", role_name)

finally:
    db.close()
