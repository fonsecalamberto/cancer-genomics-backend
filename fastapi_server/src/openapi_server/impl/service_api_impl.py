# coding: utf-8

from typing import Dict, List
from uuid import uuid4
from fastapi import HTTPException

from pydantic import BaseModel
from cancer_genomics_api.apis.service_api import BaseServiceApi
from cancer_genomics_api.models.message_response import MessageResponse
from cancer_genomics_api.models.service import Service
from cancer_genomics_api.models.service_reference import ServiceReference
from openapi_server.impl.odm_models import ServiceDocument

class ServiceApiImpl(BaseServiceApi):
    """
    Implementation of the Service API
    """

    async def add_new_service(self, service: Service) -> ServiceReference:
        """
        Create a new service in the system
        
        Args:
            service: Service information to register
            
        Returns:
            A reference to the created service
        """

        new_service = ServiceDocument(
            **service.__dict__,
        )
        result = await new_service.save()
        service_ref = ServiceReference(id=str(result.id), data=result.model_dump())

        return service_ref

    async def delete_service_by_id(self, id: str) -> MessageResponse:
        """
        Delete a service by its ID
        
        Args:
            id: The ID of the service to delete
            
        Returns:
            MessageResponse: Response confirming the deletion
        """
        service = await ServiceDocument.get(id)
        
        if not service:
            raise HTTPException(status_code=404, detail=f"Service with id {id} not found")

        await service.delete()
        
        # Return a properly formatted MessageResponse
        return MessageResponse(
            message=f"Service with id {id} successfully deleted"
        )

    async def get_service_by_id(self, id: str) -> Service:
        """
        Get a service by its ID
        
        Args:
            id: The ID of the service to retrieve
            
        Returns:
            The service information
        """
        service = await ServiceDocument.get(id)

        return service

    async def get_services(self) -> List[ServiceReference]:
        """
        Get a list of all services
        
        Returns:
            List of service references
        """
        result = await ServiceDocument.aggregate([
            {
                "$project": {
                    "id": { "$toString": "$_id" },
                    "data": "$$ROOT"
                }
            }
        ], projection_model=ServiceReference).to_list()

        return result

    async def update_service(self, id: str, service: Service) -> Service:
        """
        Update an existing service
        
        Args:
            id: The ID of the service to update
            service: Updated service information
            
        Returns:
            The updated service information
        """
        new_service = ServiceDocument(id=id, **service.__dict__)
        result = await new_service.replace()
        
        return result
