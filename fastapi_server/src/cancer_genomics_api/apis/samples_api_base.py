# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import Field, StrictStr
from typing import List
from typing_extensions import Annotated
from cancer_genomics_api.models.message_response import MessageResponse
from cancer_genomics_api.models.sample import Sample
from cancer_genomics_api.models.sample_reference import SampleReference
from cancer_genomics_api.models.update_sample200_response import UpdateSample200Response
from cancer_genomics_api.models.update_sample_request import UpdateSampleRequest


class BaseSamplesApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        BaseSamplesApi.subclasses = BaseSamplesApi.subclasses + (cls,)
    async def get_all_samples(
        self,
    ) -> List[SampleReference]:
        """Retrieve all samples in the system"""
        ...


    async def get_sample_by_id(
        self,
        id: Annotated[StrictStr, Field(description="Sample ID")],
    ) -> Sample:
        """Get sample by id"""
        ...


    async def update_sample(
        self,
        id: Annotated[StrictStr, Field(description="Sample ID to update")],
        update_sample_request: Annotated[UpdateSampleRequest, Field(description="Sample data to update")],
    ) -> UpdateSample200Response:
        """Update an existing sample by ID"""
        ...
