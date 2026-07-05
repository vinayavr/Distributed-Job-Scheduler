# Distributed Job Scheduler

A production-inspired **Distributed Job Scheduling Platform** built using **FastAPI** and **PostgreSQL**. The project is designed to provide a scalable and maintainable backend architecture for reliable asynchronous background job processing. The implementation emphasizes clean architecture, database design, concurrency-aware scheduling, authentication, and extensibility.

---

# Features

- JWT-based Authentication
- User Registration and Login
- Protected REST APIs
- Layered Architecture (API → Service → Repository → Database)
- SQLAlchemy ORM Models
- PostgreSQL Database Integration
- Queue Engine
- Worker Service
- Retry Service
- Reaper Service
- Heartbeat Service
- Batch Monitor Service
- Automatic OpenAPI / Swagger Documentation
- Comprehensive Architecture & Database Documentation

---

# Planned Enhancements

- Web Dashboard
- Queue Analytics & Monitoring
- Workflow Dependencies
- Role-Based Access Control (RBAC)
- Distributed Locking
- Queue Sharding
- Event-Driven Execution
- WebSocket Live Updates
- AI-assisted Failure Analysis

---

# Technology Stack

## Backend

- FastAPI
- SQLAlchemy
- PostgreSQL
- Pydantic
- JWT Authentication
- Passlib (bcrypt)

## Database

- PostgreSQL
- Relational Database Design (3NF)
- UUID Primary Keys

## Documentation

- Architecture Decision Records (ADR)
- Entity Relationship Diagram (ERD)
- System Architecture
- API Design
- Database Design

---

# Project Structure

```text
distributed-job-scheduler/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── auth/
│   │   ├── database/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   ├── scheduler/
│   │   ├── services/
│   │   ├── workers/
│   │   └── main.py
│   │
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│
├── README.md
└── Architecture_Design_Document.pdf
```

---

# Setup

## Clone Repository

```bash
git clone <repository-url>
cd distributed-job-scheduler
```

---

## Backend Setup

Create and activate a virtual environment.

```bash
cd backend

python -m venv .venv
```

### Windows

```bash
.venv\Scripts\activate
```

### Linux / macOS

```bash
source .venv/bin/activate
```

Install dependencies.

```bash
pip install -r requirements.txt
```

---

## Configure Environment

Create a `.env` file inside the **backend** directory.

Example:

```env
DATABASE_URL=postgresql+psycopg://postgres:<password>@localhost:5432/distributed_job_scheduler

SECRET_KEY=change_this_secret_key

ALGORITHM=HS256
```

---

## Database Setup

Ensure PostgreSQL is running and create the target database.

Initialize the database by creating the required tables using the project's SQLAlchemy models or the provided SQL schema, depending on your preferred setup.

---

## Run the Application

Start the FastAPI development server.

```bash
uvicorn app.main:app --reload
```

Application URL

```
http://127.0.0.1:8000
```

Swagger UI

```
http://127.0.0.1:8000/docs
```

OpenAPI Specification

```
http://127.0.0.1:8000/openapi.json
```

---

# Authentication

The API uses **JSON Web Tokens (JWT)** for authentication.

Supported operations include:

- User Registration
- User Login
- Protected Endpoints

Authenticated requests use:

```text
Authorization: Bearer <JWT Token>
```

---

# Documentation

The project includes a comprehensive Architecture & Design Document covering:

- System Architecture
- Architecture Decision Records (ADR)
- Database Design
- Entity Relationship Diagram (ERD)
- API Design
- Observability Design
- Security Design
- Testing Strategy
- Implementation Roadmap

Refer to the accompanying Architecture & Design Document for detailed design decisions, diagrams, and implementation rationale.

---

# Current Implementation Status

| Module | Status |
|---------|--------|
| Authentication | ✅ Implemented |
| Database Models | ✅ Implemented |
| Repository Layer | ✅ Implemented |
| Service Layer | ✅ Implemented |
| Queue Engine | ✅ Implemented |
| Worker Services | ✅ Implemented |
| Retry Service | ✅ Implemented |
| Reaper Service | ✅ Implemented |
| Heartbeat Service | ✅ Implemented |
| Batch Monitor | ✅ Implemented |
| REST APIs | ✅ Implemented |
| OpenAPI / Swagger Documentation | ✅ Implemented |
| Frontend Dashboard | 📋 Planned |
| Automated Testing | 📋 Planned |

---

# Future Scope

The current architecture has been designed to support future enhancements, including:

- Complete Web Dashboard
- Real-time Monitoring
- Distributed Worker Scaling
- Cron Scheduling
- Workflow Orchestration
- Queue Sharding
- Distributed Locking
- Event-Driven Processing
- AI-assisted Operational Analytics
- Comprehensive Automated Testing

---

# License

This project was developed as part of an engineering internship assessment for educational and evaluation purposes.