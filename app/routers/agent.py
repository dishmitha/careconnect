
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.db import get_db

from app.models.user import User
from app.models.clinic import Clinic
from app.models.clinic_service import ClinicService
from app.models.service import Service
from app.models.staff import Staff
from app.models.agent_conversation import AgentConversation

from app.utils.dependencies import get_current_user

from pydantic import BaseModel


router = APIRouter(
    prefix="/agent",
    tags=["AI Appointment Assistant"]
)


class AgentMessage(BaseModel):
    message: str


@router.post("/chat")
def chat_with_agent(
    data: AgentMessage,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    message = data.message.lower()

    if current_user.role.name not in ["patient", "pet_owner"]:
        raise HTTPException(
            status_code=403,
            detail="Only patients and pet owners can use the appointment assistant"
        )

    # Identify appointment type
    if any(word in message for word in [
        "pet", "dog", "cat", "puppy", "kitten",
        "veterinary", "vet"
    ]):
        appointment_type = "veterinary"
        clinic_types = ["veterinary", "both"]
        staff_type = "veterinarian"

    elif any(word in message for word in [
        "doctor", "human", "hospital", "health",
        "patient", "medical"
    ]):
        appointment_type = "human"
        clinic_types = ["human", "both"]
        staff_type = "doctor"

    else:
        appointment_type = None
        clinic_types = []
        staff_type = None

    if appointment_type is None:
        response = (
            "Hello! Welcome to Care Connect. "
            "I can help you find an appointment. "
            "Would you like a human healthcare appointment "
            "or a veterinary appointment for your pet?"
        )

    else:
        # Find matching clinics
        clinics = db.query(Clinic).filter(
            Clinic.is_active == True,
            Clinic.clinic_type.in_(clinic_types)
        ).all()

        if not clinics:
            response = (
                f"Sorry, no active {appointment_type} clinics "
                "are currently available."
            )

        else:
            clinic_ids = [clinic.id for clinic in clinics]

            # Find services offered by these clinics
            services = (
                db.query(
                    ClinicService,
                    Service
                )
                .join(
                    Service,
                    ClinicService.service_id == Service.id
                )
                .filter(
                    ClinicService.clinic_id.in_(clinic_ids),
                    ClinicService.is_available == True,
                    Service.is_active == True,
                    Service.service_type == appointment_type
                )
                .all()
            )

            # Find matching doctors or veterinarians
            staff_members = db.query(Staff).filter(
                Staff.clinic_id.in_(clinic_ids),
                Staff.staff_type == staff_type,
                Staff.is_available == True
            ).all()

            clinic_details = [
                {
                    "clinic_id": clinic.id,
                    "clinic_name": clinic.name,
                    "clinic_type": clinic.clinic_type,
                    "address": clinic.address,
                    "city": clinic.city
                }
                for clinic in clinics
            ]

            service_details = [
                {
                    "clinic_service_id": clinic_service.id,
                    "clinic_id": clinic_service.clinic_id,
                    "service_name": service.name,
                    "price": str(clinic_service.price)
                }
                for clinic_service, service in services
            ]

            staff_details = [
                {
                    "staff_id": member.id,
                    "clinic_id": member.clinic_id,
                    "staff_type": member.staff_type,
                    "specialization": member.specialization
                }
                for member in staff_members
            ]

            response = (
                f"I found {len(clinics)} suitable clinics, "
                f"{len(services)} available services and "
                f"{len(staff_members)} available staff members. "
                "Please select your preferred clinic, service "
                "and doctor or veterinarian. Then choose an "
                "appointment date and time."
            )

    # Save conversation
    conversation = AgentConversation(
        user_id=current_user.id,
        message=data.message,
        response=response
    )

    db.add(conversation)
    db.commit()
    db.refresh(conversation)

    result = {
        "conversation_id": conversation.id,
        "message": data.message,
        "response": response
    }

    if appointment_type:
        result["appointment_type"] = appointment_type
        result["clinics"] = clinic_details if clinics else []
        result["services"] = service_details if clinics else []
        result["staff"] = staff_details if clinics else []

    return result


@router.get("/history")
def get_agent_history(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    conversations = db.query(AgentConversation).filter(
        AgentConversation.user_id == current_user.id
    ).order_by(
        AgentConversation.created_at.desc()
    ).all()

    return conversations
