# coding: utf-8

from typing import Dict, List  # noqa: F401
import importlib
import pkgutil

from cancer_genomics_api.apis.institutes_api_base import BaseInstitutesApi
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
from cancer_genomics_api.models.institute import Institute
from cancer_genomics_api.models.institute_reference import InstituteReference


router = APIRouter()

ns_pkg = openapi_server.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.post(
    "/institutes",
    responses={
        201: {"model": InstituteReference, "description": "Institute created successfully"},
    },
    tags=["Institutes"],
    summary="Create a new institute",
    response_model_by_alias=True,
)
async def create_institute(
    institute: Institute = Body(None, description=""),
) -> InstituteReference:
    """Add a new institute to the system"""
    if not BaseInstitutesApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseInstitutesApi.subclasses[0]().create_institute(institute)


@router.get(
    "/institutes/{id}",
    responses={
        200: {"model": List[Institute], "description": "Successful operation"},
    },
    tags=["Institutes"],
    summary="Get all institutes",
    response_model_by_alias=True,
)
async def get_institute_by_id(
    id: Annotated[StrictStr, Field(description="Institute ID")] = Path(..., description="Institute ID"),
) -> List[Institute]:
    """Retrieve a list of all registered institutes"""
    if not BaseInstitutesApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseInstitutesApi.subclasses[0]().get_institute_by_id(id)


@router.get(
    "/institutes",
    responses={
        200: {"model": List[InstituteReference], "description": "Successful operation"},
    },
    tags=["Institutes"],
    summary="Get all institutes",
    response_model_by_alias=True,
)
async def get_institutes(
) -> List[InstituteReference]:
    """Retrieve a list of all registered institutes"""
    if not BaseInstitutesApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseInstitutesApi.subclasses[0]().get_institutes()


@router.put(
    "/institutes/{id}",
    responses={
        200: {"model": InstituteReference, "description": "Institute replaced successfully"},
        400: {"description": "Invalid input"},
        404: {"description": "Institute not found"},
    },
    tags=["Institutes"],
    summary="Replace institute data",
    response_model_by_alias=True,
)
async def replace_institute(
    id: Annotated[StrictStr, Field(description="Institute ID to replace")] = Path(..., description="Institute ID to replace"),
    institute: Institute = Body(None, description=""),
) -> InstituteReference:
    if not BaseInstitutesApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseInstitutesApi.subclasses[0]().replace_institute(id, institute)
