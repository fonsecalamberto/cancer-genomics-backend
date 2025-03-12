# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import Field, StrictStr
from typing import List
from typing_extensions import Annotated
from cancer_genomics_api.models.add_new_sample400_response import AddNewSample400Response
from cancer_genomics_api.models.service import Service
from cancer_genomics_api.models.service_reference import ServiceReference


class BaseServiceApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        BaseServiceApi.subclasses = BaseServiceApi.subclasses + (cls,)
    async def add_new_service(
        self,
        service: Annotated[Service, Field(description="New service details")],
    ) -> ServiceReference:
        """Add new service"""
        ...


    async def delete_service_by_id(
        self,
        id: Annotated[StrictStr, Field(description="The ID of the service to delete")],
    ) -> AddNewSample400Response:
        """Delete service by id"""
        ...


    async def get_service_by_id(
        self,
        id: Annotated[StrictStr, Field(description="The ID of the service to retrieve")],
    ) -> Service:
        """Get service by id"""
        ...


    async def get_services(
        self,
    ) -> List[ServiceReference]:
        """Get services"""
        ...


    async def update_service(
        self,
        id: Annotated[StrictStr, Field(description="The ID of the service to update")],
        service: Annotated[Service, Field(description="Updated service details")],
    ) -> Service:
        """Update service"""
        ...
