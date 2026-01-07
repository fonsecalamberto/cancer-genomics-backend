# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import Field, StrictStr
from typing import Any, List
from typing_extensions import Annotated
from cancer_genomics_api.models.delete_patient200_response import DeletePatient200Response
from cancer_genomics_api.models.message_response import MessageResponse
from cancer_genomics_api.models.patient import Patient
from cancer_genomics_api.models.patient_reference import PatientReference
from cancer_genomics_api.models.update_patient200_response import UpdatePatient200Response
from cancer_genomics_api.models.update_patient_request import UpdatePatientRequest


class BasePatientsApi:
    subclasses: ClassVar[Tuple] = ()

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        BasePatientsApi.subclasses = BasePatientsApi.subclasses + (cls,)
    async def delete_patient(
        self,
        id: Annotated[StrictStr, Field(description="Patient ID to delete")],
    ) -> DeletePatient200Response:
        """Delete a patient and all associated samples"""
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


    async def update_patient(
        self,
        id: Annotated[StrictStr, Field(description="Patient ID to update")],
        update_patient_request: Annotated[UpdatePatientRequest, Field(description="Patient data to update")],
    ) -> UpdatePatient200Response:
        """Update an existing patient by ID"""
        ...
