from typing import List
from pydantic import BaseModel

from cancer_genomics_api.apis.orders_api import BaseOrdersApi
from cancer_genomics_api.models.new_order import NewOrder
from cancer_genomics_api.models.order import Order
from cancer_genomics_api.models.order_reference import OrderReference
from openapi_server.impl.odm_models import OrderDocument

class OrdersApiImpl(BaseOrdersApi):
    """
    Implementation of the Orders API
    """
    
    async def get_order_by_id(self, id: str) -> Order:
        """
        Retrieves an order's data from the system

        Args:
            id (str): The ID of the order

        Returns:
            Order: The order's data
        """        
        order = await OrderDocument.get(id)

        return order
    
    async def get_orders(self, query: str) -> List[Order]:
        """
        Retrieves all order data from the system

        Args:
            query (str): The query used when searching the database

        Returns:
            List[Order]: A list of references to all orders
        """        
        result = await OrderDocument.aggregate([
            {
                "$project": {
                    "id": { "$toString": "$_id" },
                    "data": "$$ROOT"
                }
            }
        ], projection_model=OrderReference).to_list()

        return result