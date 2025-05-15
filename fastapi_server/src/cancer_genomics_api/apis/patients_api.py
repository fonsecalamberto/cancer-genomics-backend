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
from typing import List
from typing_extensions import Annotated
from cancer_genomics_api.models.message_response import MessageResponse
from cancer_genomics_api.models.patient import Patient
from cancer_genomics_api.models.patient_reference import PatientReference


router = APIRouter()

ns_pkg = openapi_server.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.post(
    "/patients",
    responses={
        201: {"model": PatientReference, "description": "Created"},
        422: {"model": MessageResponse, "description": "Unprocessable content"},
    },
    tags=["Patients"],
    summary="Add a new patient",
    response_model_by_alias=True,
)
async def add_new_patient(
    patient: Annotated[Patient, Field(description="New patient")] = Body(None, description="New patient"),
) -> PatientReference:
    """Add new patient"""
    if not BasePatientsApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BasePatientsApi.subclasses[0]().add_new_patient(patient)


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
