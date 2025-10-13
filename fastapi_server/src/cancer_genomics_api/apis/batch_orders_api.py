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
from typing import Any, List
from typing_extensions import Annotated
from cancer_genomics_api.models.batch_order import BatchOrder
from cancer_genomics_api.models.batch_order_reference import BatchOrderReference
from cancer_genomics_api.models.delete_batch_order200_response import DeleteBatchOrder200Response
from cancer_genomics_api.models.delete_patient_sample200_response import DeletePatientSample200Response
from cancer_genomics_api.models.message_response import MessageResponse
from cancer_genomics_api.models.patient import Patient
from cancer_genomics_api.models.patient_reference import PatientReference
from cancer_genomics_api.models.sample import Sample
from cancer_genomics_api.models.sample_reference import SampleReference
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
    "/batchOrders/{batch_order_id}/patients/{patient_id}/samples",
    responses={
        201: {"model": SampleReference, "description": "Sample created"},
        400: {"model": MessageResponse, "description": "Bad request"},
    },
    tags=["Batch Orders"],
    summary="Add a new sample to a patient",
    response_model_by_alias=True,
)
async def add_new_sample_to_patient(
    batch_order_id: Annotated[StrictStr, Field(description="Batch Order ID")] = Path(..., description="Batch Order ID"),
    patient_id: Annotated[StrictStr, Field(description="Patient ID")] = Path(..., description="Patient ID"),
    sample: Annotated[Sample, Field(description="New sample details")] = Body(None, description="New sample details"),
) -> SampleReference:
    """Add new sample to patient"""
    if not BaseBatchOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseBatchOrdersApi.subclasses[0]().add_new_sample_to_patient(batch_order_id, patient_id, sample)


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


@router.delete(
    "/batchOrders/{id}",
    responses={
        200: {"model": DeleteBatchOrder200Response, "description": "Batch order deleted successfully"},
        400: {"description": "Cannot delete batch order - has associated samples or orders"},
        404: {"description": "Batch order not found"},
    },
    tags=["Batch Orders"],
    summary="Delete a batch order",
    response_model_by_alias=True,
)
async def delete_batch_order(
    id: Annotated[StrictStr, Field(description="Batch Order ID")] = Path(..., description="Batch Order ID"),
) -> DeleteBatchOrder200Response:
    """Delete a batch order and its associated data"""
    if not BaseBatchOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseBatchOrdersApi.subclasses[0]().delete_batch_order(id)


@router.delete(
    "/batchOrders/{batch_order_id}/patients/{patient_id}/samples",
    responses={
        200: {"model": DeletePatientSample200Response, "description": "Sample deleted successfully"},
        400: {"model": MessageResponse, "description": "Bad request"},
        404: {"model": MessageResponse, "description": "Not found"},
    },
    tags=["Batch Orders"],
    summary="Delete a sample from a patient",
    response_model_by_alias=True,
)
async def delete_patient_sample(
    batch_order_id: Annotated[StrictStr, Field(description="Batch Order ID")] = Path(..., description="Batch Order ID"),
    patient_id: Annotated[StrictStr, Field(description="Patient ID")] = Path(..., description="Patient ID"),
    sample_code: Annotated[StrictStr, Field(description="Sample Code to delete")] = Query(None, description="Sample Code to delete", alias="sampleCode"),
) -> DeletePatientSample200Response:
    """Delete a sample from a patient in a batch order using sample code"""
    if not BaseBatchOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseBatchOrdersApi.subclasses[0]().delete_patient_sample(batch_order_id, patient_id, sample_code)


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
    "/batchOrders/{batch_order_id}/patients/{patient_id}/samples",
    responses={
        200: {"model": List[Sample], "description": "OK"},
    },
    tags=["Batch Orders"],
    summary="Get patient samples",
    response_model_by_alias=True,
)
async def get_patient_samples(
    batch_order_id: Annotated[StrictStr, Field(description="Batch Order ID")] = Path(..., description="Batch Order ID"),
    patient_id: Annotated[StrictStr, Field(description="Patient ID")] = Path(..., description="Patient ID"),
) -> List[Sample]:
    """Get patient samples"""
    if not BaseBatchOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseBatchOrdersApi.subclasses[0]().get_patient_samples(batch_order_id, patient_id)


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


@router.post(
    "/batchOrders/{id}/submit",
    responses={
        200: {"model": BatchOrderReference, "description": "OK"},
    },
    tags=["Batch Orders"],
    summary="Submit a batch order",
    response_model_by_alias=True,
)
async def submit_batch_order(
    id: Annotated[StrictStr, Field(description="Batch Order ID")] = Path(..., description="Batch Order ID"),
) -> BatchOrderReference:
    """Submit a batch order"""
    if not BaseBatchOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseBatchOrdersApi.subclasses[0]().submit_batch_order(id)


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
