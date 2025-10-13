# coding: utf-8

from typing import ClassVar, Dict, List, Tuple  # noqa: F401

from pydantic import Field, StrictStr
from typing import Any, List
from typing_extensions import Annotated
from cancer_genomics_api.models.batch_order import BatchOrder
from cancer_genomics_api.models.batch_order_reference import BatchOrderReference
from cancer_genomics_api.models.delete_batch_order200_response import DeleteBatchOrder200Response
from cancer_genomics_api.models.delete_patient_sample200_response import DeletePatientSample200Response
from cancer_genomics_api.models.message_response import MessageResponse
from cancer_genomics_api.models.patient import Patient
from cancer_genomics_api.models.patient_reference import PatientReference
from cancer_genomics_api.models.sample import Sample
from cancer_genomics_api.models.sample_reference import SampleReference
from cancer_genomics_api.models.update_batch_order_status_request import UpdateBatchOrderStatusRequest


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


    async def add_new_sample_to_patient(
        self,
        batch_order_id: Annotated[StrictStr, Field(description="Batch Order ID")],
        patient_id: Annotated[StrictStr, Field(description="Patient ID")],
        sample: Annotated[Sample, Field(description="New sample details")],
    ) -> SampleReference:
        """Add new sample to patient"""
        ...


    async def add_patient_to_batch(
        self,
        id: Annotated[StrictStr, Field(description="Batch Order ID")],
        patient: Annotated[Patient, Field(description="New patient")],
    ) -> PatientReference:
        """Add a new patient to a batch order"""
        ...


    async def delete_batch_order(
        self,
        id: Annotated[StrictStr, Field(description="Batch Order ID")],
    ) -> DeleteBatchOrder200Response:
        """Delete a batch order and its associated data"""
        ...


    async def delete_patient_sample(
        self,
        batch_order_id: Annotated[StrictStr, Field(description="Batch Order ID")],
        patient_id: Annotated[StrictStr, Field(description="Patient ID")],
        sample_code: Annotated[StrictStr, Field(description="Sample Code to delete")],
    ) -> DeletePatientSample200Response:
        """Delete a sample from a patient in a batch order using sample code"""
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


    async def get_patient_samples(
        self,
        batch_order_id: Annotated[StrictStr, Field(description="Batch Order ID")],
        patient_id: Annotated[StrictStr, Field(description="Patient ID")],
    ) -> List[Sample]:
        """Get patient samples"""
        ...


    async def get_patients_by_batch(
        self,
        id: Annotated[StrictStr, Field(description="Batch Order ID")],
    ) -> List[PatientReference]:
        """Get patients by batch order"""
        ...


    async def replace_batch_order(
        self,
        batch_order: Annotated[BatchOrder, Field(description="Full batch order object to replace the existing one")],
    ) -> BatchOrderReference:
        """Replace the entire batch order with a new object"""
        ...


    async def submit_batch_order(
        self,
        id: Annotated[StrictStr, Field(description="Batch Order ID")],
    ) -> BatchOrderReference:
        """Submit a batch order"""
        ...


    async def update_batch_order_status(
        self,
        id: Annotated[StrictStr, Field(description="Batch Order ID")],
        update_batch_order_status_request: Annotated[UpdateBatchOrderStatusRequest, Field(description="Updated status")],
    ) -> BatchOrderReference:
        """Update the status of a specific batch order"""
        ...
