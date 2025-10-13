# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import Field, StrictStr
from typing import Any, List
from typing_extensions import Annotated
from cancer_genomics_api.models.delete_institute200_response import DeleteInstitute200Response
from cancer_genomics_api.models.institute import Institute
from cancer_genomics_api.models.institute_patch_input import InstitutePatchInput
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


    async def delete_institute(
        self,
        id: Annotated[StrictStr, Field(description="Institute ID to delete")],
    ) -> DeleteInstitute200Response:
        """Delete an institute by its ID"""
        ...


    async def get_institute_by_id(
        self,
        id: Annotated[StrictStr, Field(description="Institute ID")],
    ) -> Institute:
        """Retrieve an institute by its ID"""
        ...


    async def get_institutes(
        self,
    ) -> List[InstituteReference]:
        """Retrieve a list of all registered institutes"""
        ...


    async def update_institute(
        self,
        id: Annotated[StrictStr, Field(description="Institute ID to update")],
        institute_patch_input: InstitutePatchInput,
    ) -> InstituteReference:
        ...
