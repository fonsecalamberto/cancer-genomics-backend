from typing import Dict, List
from uuid import uuid4
from fastapi import HTTPException

from cancer_genomics_api.apis.samples_api_base import BaseSamplesApi
from cancer_genomics_api.models.sample import Sample
from cancer_genomics_api.models.sample_reference import SampleReference
from openapi_server.utils.object_counters import issue_object_code
from openapi_server.impl.odm_models import SampleDocument

class SamplesApiImpl(BaseSamplesApi):
    """
    Implementation of the Samples API
    """
    
    async def add_new_sample(self, sample: Sample) -> SampleReference:
        """
        Register a new sample in the system
        
        Args:
            sample: Sample information to register
            
        Returns:
            A reference to the created sample
        """
        batch_code_sample = sample.batch_order.data.batch_code

        # TODO: address sample code counter
        new_sample = SampleDocument(
            **sample.__dict__,
            sampleCode=batch_code_sample + "0000", 
            status='FOR RECEIVING'
        )
        result = await new_sample.save()
        sample_ref = SampleReference(id=str(result.id), data=result.model_dump())

        return sample_ref
    
    async def get_sample_by_id(self, id: str) -> Sample:
        """
        Get a sample by its ID
        
        Args:
            id: The ID of the sample to retrieve
            
        Returns:
            The sample information
        """
        result = await SampleDocument.get(id)
        
        return result
    
    async def get_samples(self) -> List[SampleReference]:
        """
        Get a list of all samples
        
        Returns:
            List of sample references
        """
        # Return references to all samples
        result = await SampleDocument.aggregate([
            {
                "$project": {
                    "id": { "$toString": "$_id" },
                    "data": "$$ROOT"
                }
            }
        ], projection_model=SampleReference).to_list()

        return result