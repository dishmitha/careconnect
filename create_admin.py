
from getpass import getpass

from app.database.db import SessionLocal
from app.models.user import User
from app.models.role import Role
from app.utils.security import get_password_hash


db = SessionLocal()

try:
    name = input("Enter admin name: ").strip()
    email = input("Enter admin email: ").strip().lower()
    phone = input("Enter admin phone: ").strip()

    password = getpass("Enter admin password: ")
    confirm_password = getpass("Confirm admin password: ")

    if not name or not email or not phone:
        print("All details are required.")

    elif len(password) < 12:
        print("Password must contain at least 12 characters.")

    elif password != confirm_password:
        print("Passwords do not match.")

    else:
        existing_user = db.query(User).filter(
            (User.email == email) | (User.phone == phone)
        ).first()

        if existing_user:
            print("A user with this email or phone already exists.")

        else:
            admin_role = db.query(Role).filter(
                Role.name == "admin"
            ).first()

            if not admin_role:
                print("Admin role not found. Seed roles first.")

            else:
                admin = User(
                    full_name=name,
                    email=email,
                    phone=phone,
                    hashed_password=get_password_hash(password),
                    role_id=admin_role.id,
                    is_active=True
                )

                db.add(admin)
                db.commit()

                print("Admin account created successfully.")

finally:
    db.close()
