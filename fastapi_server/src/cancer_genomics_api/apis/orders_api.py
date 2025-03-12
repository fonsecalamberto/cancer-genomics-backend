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
from cancer_genomics_api.models.new_order import NewOrder
from cancer_genomics_api.models.order import Order
from cancer_genomics_api.models.order_reference import OrderReference


router = APIRouter()

ns_pkg = openapi_server.impl
for _, name, _ in pkgutil.iter_modules(ns_pkg.__path__, ns_pkg.__name__ + "."):
    importlib.import_module(name)


@router.post(
    "/orders",
    responses={
        201: {"model": OrderReference, "description": "Created"},
    },
    tags=["Orders"],
    summary="Add a new order",
    response_model_by_alias=True,
)
async def add_new_order(
    new_order: Annotated[NewOrder, Field(description="New order")] = Body(None, description="New order"),
) -> OrderReference:
    """Add new order"""
    if not BaseOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseOrdersApi.subclasses[0]().add_new_order(new_order)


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
        200: {"model": List[Order], "description": "OK"},
    },
    tags=["Orders"],
    summary="Get orders",
    response_model_by_alias=True,
)
async def get_orders(
    query: Annotated[Optional[StrictStr], Field(description="Query")] = Query(None, description="Query", alias="query"),
) -> List[Order]:
    """Get-orders"""
    if not BaseOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    return await BaseOrdersApi.subclasses[0]().get_orders(query)
