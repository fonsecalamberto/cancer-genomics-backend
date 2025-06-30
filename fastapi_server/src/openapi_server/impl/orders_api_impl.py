from typing import List
from pydantic import BaseModel

from cancer_genomics_api.apis.orders_api import BaseOrdersApi
from cancer_genomics_api.models.new_order import NewOrder
from cancer_genomics_api.models.order import Order
from cancer_genomics_api.models.order_reference import OrderReference
from cancer_genomics_api.models.order_status import OrderStatus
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
    
    async def get_orders(self, status: List[OrderStatus]) -> List[OrderReference]:
        """
        Retrieves all order data from the system

        Args:
            status (List[OrderStatus]): The status of the orders to retrieve

        Returns:
            List[Order]: A list of references to all orders
        """     
        result = []
        if status:
            # convert status to list of strings
            status_strs = [s.value for s in status]
            query = {
                "status": {
                    "$in": status_strs
                }
            }
            result = await OrderDocument.aggregate([
                {
                    "$match": query
                },
                {
                    "$project": {
                        "id": { "$toString": "$_id" },
                        "data": "$$ROOT"
                    }
                }
            ]).to_list()
        else:
            result = await OrderDocument.aggregate([
                {
                    "$project": {
                        "id": { "$toString": "$_id" },
                        "data": "$$ROOT"
                    }
                }
            ]).to_list()

        # The aggregation returns a list of objects with an 'id' and a 'data' field.
        # We need to unpack the 'data' field and add the 'id' to it to match the Order model.
        # orders = []
        # for item in result:
        #     order_data = item['data']
        #     order_data['id'] = item['id']
        #     orders.append(order_data)

        # return orders
        return result