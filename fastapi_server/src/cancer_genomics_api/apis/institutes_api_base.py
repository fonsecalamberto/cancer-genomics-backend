# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import Field, StrictStr
from typing import Any, List
from typing_extensions import Annotated
from cancer_genomics_api.models.institute import Institute
from cancer_genomics_api.models.institute_reference import InstituteReference


class BaseInstitutesApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        BaseInstitutesApi.subclasses = BaseInstitutesApi.subclasses + (cls,)
    async def create_institute(
        self,
        institute: Institute,
    ) -> InstituteReference:
        """Add a new institute to the system"""
        ...


    async def get_institute_by_id(
        self,
        id: Annotated[StrictStr, Field(description="Institute ID")],
    ) -> List[Institute]:
        """Retrieve a list of all registered institutes"""
        ...


    async def get_institutes(
        self,
    ) -> List[InstituteReference]:
        """Retrieve a list of all registered institutes"""
        ...


    async def replace_institute(
        self,
        id: Annotated[StrictStr, Field(description="Institute ID to replace")],
        institute: Institute,
    ) -> InstituteReference:
        ...
