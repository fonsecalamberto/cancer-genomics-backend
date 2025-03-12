# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import Field, StrictStr
from typing import List, Optional
from typing_extensions import Annotated
from cancer_genomics_api.models.add_new_sample400_response import AddNewSample400Response
from cancer_genomics_api.models.sample import Sample


class BaseSamplesApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        BaseSamplesApi.subclasses = BaseSamplesApi.subclasses + (cls,)
    async def add_new_sample(
        self,
        sample: Annotated[Sample, Field(description="New sample details")],
    ) -> Sample:
        """Add new sample"""
        ...


    async def get_sample_by_id(
        self,
        id: Annotated[StrictStr, Field(description="Sample ID")],
    ) -> Sample:
        """Get sample by id"""
        ...


    async def get_samples(
        self,
        query: Annotated[Optional[StrictStr], Field(description="Query")],
    ) -> List[Sample]:
        """Get samples"""
        ...
