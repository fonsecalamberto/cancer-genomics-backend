from typing import Dict, List
from uuid import uuid4
from fastapi import HTTPException

from cancer_genomics_api.apis.samples_api import BaseSamplesApi
from cancer_genomics_api.models.sample import Sample
from cancer_genomics_api.models.sample_reference import SampleReference
from openapi_server.utils.object_counters import issue_object_code
from openapi_server.impl.odm_models import BatchOrderDocument, SampleDocument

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
        batch_code = sample.patient.data.batch_order[0].data.batch_code
        sample_count = sample.batch_order.data.sample_counter

        new_sample = SampleDocument(**dict(
            sample.__dict__,
            sampleCode=f'{batch_code}-S-{sample_count:03X}',
            status='FOR RECEIVING'
        ))
        result = await new_sample.save()
        sample_ref = SampleReference(id=str(result.id), data=result.model_dump())

        # increment counter (for code generation)
        await BatchOrderDocument.find_one(BatchOrderDocument.id == sample.batch_order.id).inc({BatchOrderDocument.sample_counter: 1})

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
    
    async def get_samples(self, query: str) -> List[SampleReference]:
        """
        Get a list of all samples

        Args:
            query (str): The query used when searching the database

        Returns:
            List[SampleReference]: List of sample references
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

    async def get_all_samples(self) -> List[SampleReference]:
        """
        Retrieve all samples from the database
        
        Returns:
            List[SampleReference]: List of all samples with their data
        """
        try:
            # Use aggregation to get all samples with proper formatting
            samples = await SampleDocument.aggregate([
                {
                    '$project': {
                        'id': {'$toString': '$_id'},
                        'data': {
                            'sampleCode': '$sampleCode',
                            'status': '$status',
                            'sampleType': '$sampleType',
                            'service': '$service',
                            '_id': {'$toString': '$_id'}
                        }
                    }
                }
            ]).to_list(None)

            # Convert to SampleReference objects
            return [
                SampleReference(
                    id=sample['id'],
                    data=sample['data']
                ) for sample in samples
            ]

        except Exception as e:
            print(f"Error fetching samples: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Error retrieving samples: {str(e)}"
            )