# coding: utf-8

from typing import Dict, List  # noqa: F401
import importlib
import pkgutil

from cancer_genomics_api.apis.patients_api_base import BasePatientsApi
import openapi_server.impl

from fastapi import (  # noqa: F401
    APIRouter,
    Body,
    Cookie,
    Depends,
    Form,
    Header,
    HTTPException,
    Path,
    Query,
    Response,
    Security,
    status,
)

from cancer_genomics_api.models.extra_models import TokenModel  # noqa: F401
from pydantic import Field, StrictStr
from typing import Any, List
from typing_extensions import Annotated
from cancer_genomics_api.models.delete_patient200_response import DeletePatient200Response
from cancer_genomics_api.models.message_response import MessageResponse
from cancer_genomics_api.models.patient import Patient
from cancer_genomics_api.models.patient_reference import PatientReference
from cancer_genomics_api.models.update_patient200_response import UpdatePatient200Response
from cancer_genomics_api.models.update_patient_request import UpdatePatientRequest


router = APIRouter()

ns_pkg = openapi_server.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.delete(
    "/patients/{id}",
    responses={
        200: {"model": DeletePatient200Response, "description": "Patient deleted successfully"},
        400: {"description": "Cannot delete patient - has associated orders or is not in DRAFT status"},
        404: {"model": MessageResponse, "description": "Not found"},
    },
    tags=["Patients"],
    summary="Delete a patient",
    response_model_by_alias=True,
)
async def delete_patient(
    id: Annotated[StrictStr, Field(description="Patient ID to delete")] = Path(..., description="Patient ID to delete"),
) -> DeletePatient200Response:
    """Delete a patient and all associated samples"""
    if not BasePatientsApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BasePatientsApi.subclasses[0]().delete_patient(id)


@router.get(
    "/patients",
    responses={
        200: {"model": List[PatientReference], "description": "List of patients"},
    },
    tags=["Patients"],
    summary="Get all patients",
    response_model_by_alias=True,
)
async def get_all_patients(
) -> List[PatientReference]:
    """Get all patients"""
    if not BasePatientsApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BasePatientsApi.subclasses[0]().get_all_patients()


@router.get(
    "/patients/{id}",
    responses={
        200: {"model": Patient, "description": "OK"},
    },
    tags=["Patients"],
    summary="Get patient by id",
    response_model_by_alias=True,
)
async def get_patient_by_id(
    id: Annotated[StrictStr, Field(description="Patient ID")] = Path(..., description="Patient ID"),
) -> Patient:
    """Get patient by id"""
    if not BasePatientsApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BasePatientsApi.subclasses[0]().get_patient_by_id(id)


@router.patch(
    "/patients/{id}",
    responses={
        200: {"model": UpdatePatient200Response, "description": "Patient updated successfully"},
        400: {"model": MessageResponse, "description": "Bad request"},
        404: {"model": MessageResponse, "description": "Not found"},
    },
    tags=["Patients"],
    summary="Update an existing patient",
    response_model_by_alias=True,
)
async def update_patient(
    id: Annotated[StrictStr, Field(description="Patient ID to update")] = Path(..., description="Patient ID to update"),
    update_patient_request: Annotated[UpdatePatientRequest, Field(description="Patient data to update")] = Body(None, description="Patient data to update"),
) -> UpdatePatient200Response:
    """Update an existing patient by ID"""
    if not BasePatientsApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BasePatientsApi.subclasses[0]().update_patient(id, update_patient_request)
