from datetime import datetime
from typing import List
from uuid import uuid4
from cancer_genomics_api.apis.batch_orders_api import BaseBatchOrdersApi
from cancer_genomics_api.models.batch_order import BatchOrder
from cancer_genomics_api.models.batch_order_reference import BatchOrderReference
from cancer_genomics_api.models.patient_reference import PatientReference
from openapi_server.impl.odm_models import BatchOrderDocument, SampleDocument
from openapi_server.utils.object_counters import issue_object_code

class BatchOrdersApiImpl(BaseBatchOrdersApi):
    """
    Implementation of the Batch Orders API
    """

    async def add_new_batch(self, batch_order: BatchOrder) -> BatchOrderReference:
        """
        Add a new batch order to the system

        Args:
            batch_order (BatchOrder): Batch Order information to add

        Returns:
            BatchOrderReference: A reference to the created batch order
        """

        # TODO:
        # - FIX BATCH CODE
        # - MAKE STATUS ENUM
        new_batch = BatchOrderDocument(**dict(
            batch_order.__dict__,
            batchCode="PGC-00000",
            status="DRAFT",
            orderCount=0,
            dateUpdated=datetime.now()
        ))

        result = await new_batch.save()
        batch_ref = BatchOrderReference(id=str(result.id), data=result.model_dump())

        return batch_ref
    
    async def get_batch_by_id(self, id: str) -> BatchOrder:
        """
        Get a batch order by its ID

        Args:
            id (str): The ID of the batch order to retrieve

        Returns:
            BatchOrder: The batch order information
        """
        result = await BatchOrderDocument.get(id)

        return result
    
    async def get_batch_orders(self) -> List[BatchOrderReference]:
        result = await BatchOrderDocument.aggregate([
            {
                "$project": {
                    "id": { "$toString": "$_id" },
                    "data": "$$ROOT"
                }
            }
        ], projection_model=BatchOrderReference).to_list()

        return result
    
    async def get_patients_by_batch(self, id: str) -> List[PatientReference]:
        batch = await BatchOrderDocument.get(id)
        patients = list({order.patient for order in batch.order})

        return patients