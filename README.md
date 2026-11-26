
# Care Connect
### Clinic & Veterinary Appointment Agent

Care Connect is a centralized healthcare appointment management backend designed for both human healthcare clinics and veterinary hospitals.

The platform allows patients and pet owners to book appointments, while doctors, veterinarians, receptionists and administrators manage clinic operations through role-based access.


## Live Deployment

**Backend API:** https://careconnect-backend-hm0p.onrender.com/

**Swagger API Documentation:** https://careconnect-backend-hm0p.onrender.com/docs


## Features

- User registration and JWT authentication
- Role-based access control
- Multiple clinic management
- Human and veterinary services
- Doctor and veterinarian management
- Staff availability management
- Online appointment booking
- Appointment cancellation and rescheduling
- Receptionist-assisted bookings and walk-ins
- Appointment check-in and completion
- Patient medical records
- Pet medical records
- Appointment notifications
- Admin dashboard and user management
- Guided AI appointment assistant
- Conversation history

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python |
| API Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database Migrations | Alembic |
| Authentication | JWT |
| API Documentation | Swagger UI |
| Validation | Pydantic |

## Project Structure

```text
Care Connect/
│
├── app/
│   ├── database/
│   ├── models/
│   ├── schemas/
│   ├── routers/
│   ├── services/
│   ├── utils/
│   └── main.py
│
├── migrations/
├── .gitignore
├── alembic.ini
├── create_admin.py
└── create_staff_user.py
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd "Care Connect"
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install fastapi uvicorn sqlalchemy psycopg[binary] alembic python-dotenv email-validator passlib[bcrypt] python-jose[cryptography]
```

### 5. Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/care_connect_db
SECRET_KEY=YOUR_SECRET_KEY
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

Replace the placeholder values with your local credentials.

Never upload `.env` to GitHub.

### 6. Run database migrations

```bash
alembic upgrade head
```

### 7. Start the backend server

```bash
uvicorn app.main:app --reload
```

## API Documentation

Once the server starts, open:

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- Health Check: http://127.0.0.1:8000/health

## Main API Modules

| Module | Purpose |
|---|---|
| Authentication | Registration and login |
| Clinics | Clinic management |
| Services | Healthcare service management |
| Staff | Doctor and veterinarian management |
| Availability | Staff schedules |
| Patients | Patient profiles |
| Pets | Pet profiles |
| Appointments | Booking and appointment management |
| Receptionist | Walk-ins and assisted bookings |
| Doctor | Appointment management |
| Medical Records | Patient and pet records |
| Notifications | Appointment notifications |
| Admin | Dashboard and user management |
| AI Assistant | Guided appointment assistance |

## User Roles

- Patient
- Pet Owner
- Doctor
- Veterinarian
- Receptionist
- Admin

## Appointment Assistant

The guided appointment assistant helps patients and pet owners identify the appropriate healthcare category and retrieve matching clinics, services and staff.

It stores conversation history and supports both human and veterinary appointment enquiries.

It does not provide medical diagnoses or prescriptions.

## Security

- JWT-based authentication
- Password hashing
- Role-based authorization
- Protected API endpoints
- Environment-based configuration
- User-specific appointment and medical record access

## Project Status

Backend MVP implemented with FastAPI and PostgreSQL.

## Future Enhancements

- LLM-powered conversational appointment booking
- Automated email and SMS notifications
- Advanced appointment slot management
- Frontend integration
- Automated testing and deployment

---
Developed as an academic project.
