# coding: utf-8

from typing import Dict, List  # noqa: F401
import importlib
import pkgutil

from cancer_genomics_api.apis.orders_api_base import BaseOrdersApi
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
from typing import Any, List, Optional
from typing_extensions import Annotated
from cancer_genomics_api.models.order import Order
from cancer_genomics_api.models.order_reference import OrderReference
from cancer_genomics_api.models.order_status import OrderStatus
from cancer_genomics_api.models.update_order_status_request import UpdateOrderStatusRequest


router = APIRouter()

ns_pkg = openapi_server.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.get(
    "/orders/{id}",
    responses={
        200: {"model": Order, "description": "OK"},
    },
    tags=["Orders"],
    summary="Get orders by id",
    response_model_by_alias=True,
)
async def get_order_by_id(
    id: Annotated[StrictStr, Field(description="Order ID")] = Path(..., description="Order ID"),
) -> Order:
    """Get order by id"""
    if not BaseOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseOrdersApi.subclasses[0]().get_order_by_id(id)


@router.get(
    "/orders",
    responses={
        200: {"model": List[OrderReference], "description": "OK"},
    },
    tags=["Orders"],
    summary="Get orders",
    response_model_by_alias=True,
)
async def get_orders(
    status: Annotated[Optional[List[OrderStatus]], Field(description="Filter by status")] = Query(None, description="Filter by status", alias="status"),
    batch_order_ids: Annotated[Optional[List[StrictStr]], Field(description="Filter by batch order ids")] = Query(None, description="Filter by batch order ids", alias="batchOrderIds"),
) -> List[OrderReference]:
    """Get-orders"""
    if not BaseOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseOrdersApi.subclasses[0]().get_orders(status, batch_order_ids)


@router.patch(
    "/orders/{id}",
    responses={
        200: {"model": OrderReference, "description": "Order status updated successfully"},
        400: {"description": "Invalid status transition"},
        404: {"description": "Order not found"},
    },
    tags=["Orders"],
    summary="Update order status",
    response_model_by_alias=True,
)
async def update_order_status(
    id: Annotated[StrictStr, Field(description="Order ID")] = Path(..., description="Order ID"),
    update_order_status_request: Annotated[UpdateOrderStatusRequest, Field(description="New status for the order")] = Body(None, description="New status for the order"),
) -> OrderReference:
    """Update the status of an order. Valid status transitions will be enforced."""
    if not BaseOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseOrdersApi.subclasses[0]().update_order_status(id, update_order_status_request)
