# coding: utf-8

from typing import Dict, List  # noqa: F401
import importlib
import pkgutil

from cancer_genomics_api.apis.service_api_base import BaseServiceApi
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
from cancer_genomics_api.models.add_new_sample400_response import AddNewSample400Response
from cancer_genomics_api.models.service import Service
from cancer_genomics_api.models.service_reference import ServiceReference


router = APIRouter()

ns_pkg = openapi_server.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.post(
    "/services",
    responses={
        201: {"model": ServiceReference, "description": "Service created"},
        400: {"model": AddNewSample400Response, "description": "Bad request"},
    },
    tags=["Service"],
    summary="Create a new service",
    response_model_by_alias=True,
)
async def add_new_service(
    service: Annotated[Service, Field(description="New service details")] = Body(None, description="New service details"),
) -> ServiceReference:
    """Add new service"""
    if not BaseServiceApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseServiceApi.subclasses[0]().add_new_service(service)


@router.delete(
    "/services/{id}",
    responses={
        200: {"model": AddNewSample400Response, "description": "Service successfully deleted"},
        400: {"model": AddNewSample400Response, "description": "Bad request"},
        404: {"model": AddNewSample400Response, "description": "Service not found"},
    },
    tags=["Service"],
    summary="Delete a service by ID",
    response_model_by_alias=True,
)
async def delete_service_by_id(
    id: Annotated[StrictStr, Field(description="The ID of the service to delete")] = Path(..., description="The ID of the service to delete"),
) -> AddNewSample400Response:
    """Delete service by id"""
    if not BaseServiceApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseServiceApi.subclasses[0]().delete_service_by_id(id)


@router.get(
    "/services/{id}",
    responses={
        200: {"model": Service, "description": "Service details retrieved"},
        404: {"model": AddNewSample400Response, "description": "Service not found"},
    },
    tags=["Service"],
    summary="Get a service by ID",
    response_model_by_alias=True,
)
async def get_service_by_id(
    id: Annotated[StrictStr, Field(description="The ID of the service to retrieve")] = Path(..., description="The ID of the service to retrieve"),
) -> Service:
    """Get service by id"""
    if not BaseServiceApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseServiceApi.subclasses[0]().get_service_by_id(id)


@router.get(
    "/services",
    responses={
        200: {"model": List[ServiceReference], "description": "List of services"},
        500: {"model": AddNewSample400Response, "description": "Server error"},
    },
    tags=["Service"],
    summary="Get all services",
    response_model_by_alias=True,
)
async def get_services(
) -> List[ServiceReference]:
    """Get services"""
    if not BaseServiceApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseServiceApi.subclasses[0]().get_services()


@router.put(
    "/services/{id}",
    responses={
        200: {"model": Service, "description": "Service updated"},
        400: {"model": AddNewSample400Response, "description": "Bad request"},
        404: {"model": AddNewSample400Response, "description": "Service not found"},
    },
    tags=["Service"],
    summary="Update a service by ID",
    response_model_by_alias=True,
)
async def update_service(
    id: Annotated[StrictStr, Field(description="The ID of the service to update")] = Path(..., description="The ID of the service to update"),
    service: Annotated[Service, Field(description="Updated service details")] = Body(None, description="Updated service details"),
) -> Service:
    """Update service"""
    if not BaseServiceApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseServiceApi.subclasses[0]().update_service(id, service)
