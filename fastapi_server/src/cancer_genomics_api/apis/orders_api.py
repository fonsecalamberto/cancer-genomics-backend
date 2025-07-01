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
from typing import List, Optional
from typing_extensions import Annotated
from cancer_genomics_api.models.order import Order
from cancer_genomics_api.models.order_reference import OrderReference
from cancer_genomics_api.models.order_status import OrderStatus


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
