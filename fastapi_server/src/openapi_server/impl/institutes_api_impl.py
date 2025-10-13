from typing import List
from cancer_genomics_api.apis.institutes_api import BaseInstitutesApi
from cancer_genomics_api.models.institute import Institute
from cancer_genomics_api.models.institute_reference import InstituteReference
from openapi_server.impl.odm_models import InstituteDocument


class InstitutesApiImpl(BaseInstitutesApi):
    """
    Implementation of the Institutes API
    """
    
    async def create_institute(self, institute: Institute) -> InstituteReference:
        """
        Register a new institute in the system
        
        Args:
            institute: Institute information to register
            
        Returns:
            InstituteReference: A reference to the created institute
        """

        new_insti = InstituteDocument(**dict(
            **institute.__dict__,
            batchOrderCounter=0, 
            patientCounter=0
        ))

        result = await new_insti.save()
        insti_ref = InstituteReference(id=str(result.id), data=result.model_dump())

        return insti_ref
    
    async def get_institute_by_id(self, id: str) -> Institute:
        """
        Get a institute by its ID
        
        Args:
            id: The ID of the institute to retrieve
            
        Returns:
            The institute information
        """
        result = await InstituteDocument.get(id)
        
        return result
    
    async def get_institutes(self) -> List[InstituteReference]:
        """
        Get a list of all institutes

        Args:
            query (str): The query used when searching the database

        Returns:
            List[InstituteReference]: List of institute references
        """
        # Return references to all institutes
        result = await InstituteDocument.aggregate([
            {
                "$project": {
                    "id": { "$toString": "$_id" },
                    "data": "$$ROOT"
                }
            }
        ], projection_model=InstituteReference).to_list()

        return result

    async def update_institute(self, id: str, institute: Institute) -> InstituteReference:
        """
        Update an institute by its ID
        """
        update_data = institute.model_dump(exclude_unset=True)

        if update_data:
            db_institute = await InstituteDocument.get(id)
            await db_institute.update({"$set": update_data})

        updated_institute = await InstituteDocument.get(id)
        return InstituteReference(id=str(updated_institute.id), data=updated_institute.model_dump())
    
    async def delete_institute(self, id: str) -> None:
        """
        Delete an institute by its ID
        """
        institute = await InstituteDocument.get(id)
        await institute.delete()
        return {"message": "Institute deleted successfully", "id": id}