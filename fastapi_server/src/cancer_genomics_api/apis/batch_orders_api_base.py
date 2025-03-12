# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import Field, StrictStr
from typing import List
from typing_extensions import Annotated
from cancer_genomics_api.models.batch_order import BatchOrder
from cancer_genomics_api.models.batch_order_reference import BatchOrderReference
from cancer_genomics_api.models.patient_reference import PatientReference


class BaseBatchOrdersApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        BaseBatchOrdersApi.subclasses = BaseBatchOrdersApi.subclasses + (cls,)
    async def add_new_batch(
        self,
        batch_order: Annotated[BatchOrder, Field(description="New order")],
    ) -> BatchOrderReference:
        """Add new batch order"""
        ...


    async def get_batch_by_id(
        self,
        id: Annotated[StrictStr, Field(description="Batch Order ID")],
    ) -> BatchOrder:
        """Get batch order by id"""
        ...


    async def get_batch_orders(
        self,
    ) -> List[BatchOrderReference]:
        """Gets all orders visible to user"""
        ...


    async def get_patients_by_batch(
        self,
        id: Annotated[StrictStr, Field(description="Batch Order ID")],
    ) -> List[PatientReference]:
        """Get patients by batch order"""
        ...
