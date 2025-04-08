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
from cancer_genomics_api.models.patient_reference import PatientReference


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
    print("wahh")
    print(BaseBatchOrdersApi.subclasses)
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
