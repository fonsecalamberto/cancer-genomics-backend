# Cancer Genomics API - FastAPI Implementation Guide

This guide explains how to use and extend the FastAPI code generated from the Cancer Genomics API OpenAPI specification.

## Overview

The generated FastAPI code provides:

1. Data models for all entities in the system (Patient, Sample, Order, etc.)
2. API route definitions with input validation
3. Base classes for implementing the actual business logic

## Getting Started

### 1. Install Dependencies

```bash
cd fastapi_server
pip install -r requirements.txt
```

### 2. Run the Server

```bash
PYTHONPATH=src uvicorn cancer_genomics_api.main:app --host 0.0.0.0 --port 8080
```

Visit `http://localhost:8080/docs` to see the Swagger documentation.

## Project Structure

```
fastapi_server/
├── src/
│   ├── cancer_genomics_api/     # Main application code
│   │   ├── apis/                # API route definitions
│   │   │   ├── patients_api.py  # Router for /patients endpoints
│   │   │   ├── patients_api_base.py  # Base class for implementation
│   │   │   └── ...
│   │   ├── models/              # Pydantic data models
│   │   │   ├── patient.py       # Patient model
│   │   │   └── ...
│   │   └── main.py              # FastAPI application entry point
│   └── openapi_server/
│       └── impl/                # Your custom implementations
│           ├── patients_api_impl.py  # Implementation of patients API
│           └── ...
├── tests/                       # Test files
└── requirements.txt             # Dependencies
```

## Implementing the API

To implement the API endpoints, create classes that inherit from the base API classes:

1. Create a file in `src/openapi_server/impl/` for your implementation
2. Inherit from the corresponding base class
3. Implement the required methods

### Example: Implementing the Patients API

```python
# src/openapi_server/impl/patients_api_impl.py
from cancer_genomics_api.apis.patients_api_base import BasePatientsApi
from cancer_genomics_api.models.patient import Patient
from cancer_genomics_api.models.patient_reference import PatientReference

class PatientsApiImpl(BasePatientsApi):
    async def add_new_patient(self, patient: Patient) -> PatientReference:
        # Implementation logic here
        return PatientReference(id="123")
    
    async def get_patient_by_id(self, id: str) -> Patient:
        # Implementation logic here
        return Patient(
            patient_code="HOSP-12345678",
            first_name="John",
            last_name="Doe"
        )
```

## Connecting to a Database

For production use, you'll want to connect the API to a persistent database:

### Example with SQLAlchemy

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# Create engine
engine = create_async_engine("postgresql+asyncpg://user:password@localhost/dbname")

# Create session factory
async_session = sessionmaker(
    engine, expire_on_commit=False, class_=AsyncSession
)

# Use in API implementation
class PatientsApiImpl(BasePatientsApi):
    async def add_new_patient(self, patient: Patient) -> PatientReference:
        async with async_session() as session:
            db_patient = PatientModel(
                patient_code=patient.patient_code,
                first_name=patient.first_name,
                last_name=patient.last_name,
                # ...
            )
            session.add(db_patient)
            await session.commit()
            return PatientReference(id=str(db_patient.id))
```

## Running with Docker

The generated code includes Docker configuration for easy deployment:

```bash
cd fastapi_server
docker-compose up --build
```

## Testing

Run the automated tests to verify your implementation:

```bash
cd fastapi_server
PYTHONPATH=src pytest tests
```

## Adding Custom Endpoints

If you need to add endpoints that aren't in the OpenAPI specification:

1. Create a new router in a separate file
2. Add your custom endpoints to that router
3. Include the router in `main.py`

```python
# src/cancer_genomics_api/apis/custom_api.py
from fastapi import APIRouter

custom_router = APIRouter()

@custom_router.get("/custom-endpoint")
async def custom_endpoint():
    return {"message": "This is a custom endpoint"}

# Add to main.py
from cancer_genomics_api.apis.custom_api import custom_router
app.include_router(custom_router)
```

## API Authentication

To add authentication to the API:

1. Implement a security backend in `security_api.py`
2. Apply the authentication dependencies to routes
3. Use FastAPI's dependency injection system

## Next Steps

1. Implement all the API endpoints with proper business logic
2. Connect to a persistent database
3. Add comprehensive error handling
4. Set up logging
5. Deploy to your production environment 