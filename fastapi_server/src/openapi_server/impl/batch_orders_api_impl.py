from datetime import datetime
from typing import List
from uuid import uuid4
from src.cancer_genomics_api.apis.batch_orders_api_base import BaseBatchOrdersApi
from src.cancer_genomics_api.models.batch_order import BatchOrder
from src.cancer_genomics_api.models.batch_order_reference import BatchOrderReference
from src.openapi_server.impl.odm_models import BatchOrderDocument
from object_counters import issue_object_code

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
        # - REPLACE 'PGC' WITH INSTI CODE OR SMTH
        # - MAKE STATUS ENUM
        new_batch = BatchOrderDocument(
            **batch_order,
            batchCode="PGC-" + issue_object_code('batch'),
            status="DRAFT",
            orderCount=0,
            dateUpdated=datetime.now()
        )

        result = await new_batch.save()

        return result
    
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
                "$match": {}
            },
            {
                "$project": {
                    "id": 1,
                    "data": {
                        "$setField": {
                            "field": "id",
                            "input": "$$ROOT",
                            "value": "$$REMOVE"
                        }
                    }
                }
            }
        ], projection_model=BatchOrderReference)

        return result