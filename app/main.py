
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

# Database
from app.database.db import get_db

# Models
from app.models.user import User
from app.models.clinic import Clinic
from app.models.staff import Staff
from app.models.appointment import Appointment
from app.models.patient import Patient
from app.models.pet import Pet

# Authentication and permissions
from app.utils.dependencies import get_current_user
from app.utils.permissions import require_roles

# Routers
from app.routers import auth
from app.routers import clinics
from app.routers import services
from app.routers import staff
from app.routers import availability
from app.routers import patients
from app.routers import pets
from app.routers import appointments
from app.routers import notifications
from app.routers import receptionist
from app.routers import doctor
from app.routers import medical_records
from app.routers import admin
from app.routers import agent

# Initialize FastAPI
app = FastAPI(
    title="Care Connect",
    description="Clinic & Veterinary Appointment Agent",
    version="1.0.0"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "https://careconnect-frontend.vercel.app"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register all routers
app.include_router(auth.router)
app.include_router(clinics.router)
app.include_router(services.router)
app.include_router(staff.router)
app.include_router(availability.router)
app.include_router(patients.router)
app.include_router(pets.router)
app.include_router(appointments.router)
app.include_router(notifications.router)
app.include_router(receptionist.router)
app.include_router(doctor.router)
app.include_router(medical_records.router)
app.include_router(admin.router)
app.include_router(agent.router)


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to Care Connect API!"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


# Current user profile
@app.get("/me")
def get_my_profile(
    current_user: User = Depends(get_current_user)
):
    return {
        "id": current_user.id,
        "full_name": current_user.full_name,
        "email": current_user.email,
        "role_id": current_user.role_id
    }


# Admin dashboard
@app.get("/admin/dashboard")
def admin_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles("admin")
    )
):
    return {
        "message": "Welcome to Admin Dashboard",
        "user": current_user.full_name,
        "role": current_user.role.name,

        "statistics": {
            "total_users": db.query(User).count(),
            "total_clinics": db.query(Clinic).count(),
            "total_staff": db.query(Staff).count(),
            "total_appointments": db.query(Appointment).count(),

            "confirmed_appointments": db.query(Appointment).filter(
                Appointment.status == "confirmed"
            ).count(),

            "cancelled_appointments": db.query(Appointment).filter(
                Appointment.status == "cancelled"
            ).count(),

            "total_patients": db.query(Patient).count(),
            "total_pets": db.query(Pet).count()
        }
    }
