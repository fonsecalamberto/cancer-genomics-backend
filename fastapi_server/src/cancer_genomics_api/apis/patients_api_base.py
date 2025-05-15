# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import Field, StrictStr
from typing import List
from typing_extensions import Annotated
from cancer_genomics_api.models.message_response import MessageResponse
from cancer_genomics_api.models.patient import Patient
from cancer_genomics_api.models.patient_reference import PatientReference


class BasePatientsApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        BasePatientsApi.subclasses = BasePatientsApi.subclasses + (cls,)
    async def add_new_patient(
        self,
        patient: Annotated[Patient, Field(description="New patient")],
    ) -> PatientReference:
        """Add new patient"""
        ...


    async def get_all_patients(
        self,
    ) -> List[PatientReference]:
        """Get all patients"""
        ...


    async def get_patient_by_id(
        self,
        id: Annotated[StrictStr, Field(description="Patient ID")],
    ) -> Patient:
        """Get patient by id"""
        ...
