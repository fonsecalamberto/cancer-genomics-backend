# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import Field, StrictStr
from typing import List, Optional
from typing_extensions import Annotated
from cancer_genomics_api.models.order import Order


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
        query: Annotated[Optional[StrictStr], Field(description="Query")],
    ) -> List[Order]:
        """Get-orders"""
        ...
