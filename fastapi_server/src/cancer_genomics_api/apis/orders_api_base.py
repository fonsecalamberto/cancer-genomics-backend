# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import Field, StrictStr
from typing import Any, List, Optional
from typing_extensions import Annotated
from cancer_genomics_api.models.order import Order
from cancer_genomics_api.models.order_reference import OrderReference
from cancer_genomics_api.models.order_status import OrderStatus
from cancer_genomics_api.models.update_order_status_request import UpdateOrderStatusRequest


class BaseOrdersApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        BaseOrdersApi.subclasses = BaseOrdersApi.subclasses + (cls,)
    async def get_order_by_id(
        self,
        id: Annotated[StrictStr, Field(description="Order ID")],
    ) -> Order:
        """Get order by id"""
        ...


    async def get_orders(
        self,
        status: Annotated[Optional[List[OrderStatus]], Field(description="Filter by status")],
        batch_order_ids: Annotated[Optional[List[StrictStr]], Field(description="Filter by batch order ids")],
    ) -> List[OrderReference]:
        """Get-orders"""
        ...


    async def update_order_status(
        self,
        id: Annotated[StrictStr, Field(description="Order ID")],
        update_order_status_request: Annotated[UpdateOrderStatusRequest, Field(description="New status for the order")],
    ) -> OrderReference:
        """Update the status of an order. Valid status transitions will be enforced."""
        ...
