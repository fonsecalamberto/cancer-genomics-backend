# coding: utf-8

from typing import Dict, List  # noqa: F401
import importlib
import pkgutil

from cancer_genomics_api.apis.batch_orders_api_base import BaseBatchOrdersApi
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
from cancer_genomics_api.models.batch_order import BatchOrder
from cancer_genomics_api.models.batch_order_reference import BatchOrderReference
from cancer_genomics_api.models.patient import Patient
from cancer_genomics_api.models.patient_reference import PatientReference
from cancer_genomics_api.models.update_batch_order_status_request import UpdateBatchOrderStatusRequest


router = APIRouter()

ns_pkg = openapi_server.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.post(
    "/batchOrders",
    responses={
        201: {"model": BatchOrderReference, "description": "Created"},
    },
    tags=["Batch Orders"],
    summary="Add a new batch order",
    response_model_by_alias=True,
)
async def add_new_batch(
    batch_order: Annotated[BatchOrder, Field(description="New order")] = Body(None, description="New order"),
) -> BatchOrderReference:
    """Add new batch order"""
    if not BaseBatchOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseBatchOrdersApi.subclasses[0]().add_new_batch(batch_order)


@router.post(
    "/batchOrders/{id}/patients",
    responses={
        201: {"model": PatientReference, "description": "Created"},
    },
    tags=["Batch Orders"],
    summary="Add a new patient to a batch order",
    response_model_by_alias=True,
)
async def add_patient_to_batch(
    id: Annotated[StrictStr, Field(description="Batch Order ID")] = Path(..., description="Batch Order ID"),
    patient: Annotated[Patient, Field(description="New patient")] = Body(None, description="New patient"),
) -> PatientReference:
    """Add a new patient to a batch order"""
    if not BaseBatchOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseBatchOrdersApi.subclasses[0]().add_patient_to_batch(id, patient)


@router.get(
    "/batchOrders/{id}",
    responses={
        200: {"model": BatchOrder, "description": "OK"},
    },
    tags=["Batch Orders"],
    summary="Get batch order by id",
    response_model_by_alias=True,
)
async def get_batch_by_id(
    id: Annotated[StrictStr, Field(description="Batch Order ID")] = Path(..., description="Batch Order ID"),
) -> BatchOrder:
    """Get batch order by id"""
    if not BaseBatchOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseBatchOrdersApi.subclasses[0]().get_batch_by_id(id)


@router.get(
    "/batchOrders",
    responses={
        200: {"model": List[BatchOrderReference], "description": "OK"},
    },
    tags=["Batch Orders"],
    summary="Get all batch orders",
    response_model_by_alias=True,
)
async def get_batch_orders(
) -> List[BatchOrderReference]:
    """Gets all orders visible to user"""
    if not BaseBatchOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseBatchOrdersApi.subclasses[0]().get_batch_orders()


@router.get(
    "/batchOrders/{id}/patients",
    responses={
        200: {"model": List[PatientReference], "description": "OK"},
    },
    tags=["Batch Orders"],
    summary="Get patients by batch order",
    response_model_by_alias=True,
)
async def get_patients_by_batch(
    id: Annotated[StrictStr, Field(description="Batch Order ID")] = Path(..., description="Batch Order ID"),
) -> List[PatientReference]:
    """Get patients by batch order"""
    if not BaseBatchOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseBatchOrdersApi.subclasses[0]().get_patients_by_batch(id)


@router.put(
    "/batchOrders",
    responses={
        200: {"model": BatchOrderReference, "description": "OK"},
    },
    tags=["Batch Orders"],
    summary="Replace a specific batch order",
    response_model_by_alias=True,
)
async def replace_batch_order(
    batch_order: Annotated[BatchOrder, Field(description="Full batch order object to replace the existing one")] = Body(None, description="Full batch order object to replace the existing one"),
) -> BatchOrderReference:
    """Replace the entire batch order with a new object"""
    if not BaseBatchOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseBatchOrdersApi.subclasses[0]().replace_batch_order(batch_order)


@router.patch(
    "/batchOrders/{id}",
    responses={
        200: {"model": BatchOrderReference, "description": "OK"},
    },
    tags=["Batch Orders"],
    summary="Update the status of a specific batch order",
    response_model_by_alias=True,
)
async def update_batch_order_status(
    id: Annotated[StrictStr, Field(description="Batch Order ID")] = Path(..., description="Batch Order ID"),
    update_batch_order_status_request: Annotated[UpdateBatchOrderStatusRequest, Field(description="Updated status")] = Body(None, description="Updated status"),
) -> BatchOrderReference:
    """Update the status of a specific batch order"""
    if not BaseBatchOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseBatchOrdersApi.subclasses[0]().update_batch_order_status(id, update_batch_order_status_request)
