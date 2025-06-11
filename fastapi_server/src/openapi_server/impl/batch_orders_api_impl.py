from datetime import datetime
from typing import List
from fastapi import HTTPException
from typing_extensions import Annotated
from uuid import uuid4

from pydantic import Field, StrictStr
from cancer_genomics_api.apis.batch_orders_api import BaseBatchOrdersApi
from cancer_genomics_api.models.batch_order import BatchOrder
from cancer_genomics_api.models.batch_order_reference import BatchOrderReference
from cancer_genomics_api.models.patient_reference import PatientReference
from cancer_genomics_api.models.update_batch_order_status_request import UpdateBatchOrderStatusRequest
from openapi_server.impl.odm_models import BatchOrderDocument, InstituteDocument, PatientDocument, SampleDocument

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
        # Get institute document first
        institute = await InstituteDocument.get(batch_order.sending_institution.id)
        batch_number = institute.batch_order_counter or 0

        # Create new batch
        new_batch = BatchOrderDocument(**dict(
            batch_order.__dict__,
            batchCode=f'PGC-{batch_number:05X}',
            status="DRAFT",
            orderCount=0,
            dateUpdated=datetime.now().isoformat()
        ))

        # Save batch
        result = await new_batch.save()
        
        # Update institute counter
        institute.batch_order_counter = batch_number + 1
        await institute.save()

        # Create reference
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
        #batch = await BatchOrderDocument.get(id)
        #patients = list({order.patient for order in batch.order})
        
        results = await PatientDocument.find(PatientDocument.batch_order[0].id == id).aggregate([
            {
                "$project": {
                    "id": { "$toString": "$_id" },
                    "data": "$$ROOT"
                }
            }
        ], projection_model=PatientReference).to_list()

        return results
    
    async def update_batch_order_status(self, id: str, update_batch_order_status_request: UpdateBatchOrderStatusRequest) -> BatchOrderReference:
        """
        Update the status of a specific batch order
        
        Args:
            id: The batch order ID
            update_batch_order_status_request: The new status
            
        Returns:
            BatchOrderReference: Updated batch order reference
        """
        # First get the batch order
        batch = await BatchOrderDocument.get(id)
        if not batch:
            raise HTTPException(status_code=404, detail="Batch order not found")

        # Update the status
        batch.status = update_batch_order_status_request.status
        updated_batch = await batch.save()

        # Create and return reference
        batch_ref = BatchOrderReference(
            id=str(updated_batch.id),
            data=updated_batch.model_dump()
        )
        
        return batch_ref