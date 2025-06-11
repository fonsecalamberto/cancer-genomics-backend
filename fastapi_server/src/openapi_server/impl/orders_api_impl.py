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
    
    async def add_new_order(self, new_order: NewOrder) -> OrderReference:
        """
        Add a new order to the system

        Args:
            new_order (NewOrder): Order information to add

        Returns:
           OrderReference: A reference to the order object
        """
        order_code = new_order.sample.data.sample_code

        # clean new_order.sample.data
        new_order.sample.data = None

        # clean new_order.patient.data
        new_order.patient.data = None

        # clean new_order.service.data
        new_order.service.data = None

        new_order = OrderDocument(**dict(
            new_order.__dict__,
            orderCode=order_code[:-5] + 'O' + order_code[-4:],
            status="DRAFT"
        ))

        result = await new_order.save()
        order_ref = OrderReference(id=str(result.id), data=result.model_dump())

        return order_ref
    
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