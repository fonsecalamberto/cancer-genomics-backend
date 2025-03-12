from typing import Dict, List
from uuid import uuid4
from fastapi import HTTPException

from cancer_genomics_api.apis.samples_api_base import BaseSamplesApi
from cancer_genomics_api.models.sample import Sample
from cancer_genomics_api.models.sample_reference import SampleReference
from cancer_genomics_api.models.patient_reference import PatientReference

# Simple in-memory database for demonstration
sample_db: Dict[str, Sample] = {}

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
        # Generate a unique ID for the sample
        sample_id = str(uuid4())
        
        # Generate a sample code for tracking
        if not sample.sample_code:
            sample.sample_code = f"PGC-{sample_id[:5]}-{sample_id[5:8]}"
        
        # Set initial status if not provided
        if not sample.status:
            sample.status = "FOR RECEIVING"
        
        # Store the sample in our "database"
        sample_db[sample_id] = sample
        
        # Return a reference to the created sample
        return SampleReference(id=sample_id)
    
    async def get_sample_by_id(self, id: str) -> Sample:
        """
        Get a sample by its ID
        
        Args:
            id: The ID of the sample to retrieve
            
        Returns:
            The sample information
        """
        # Return the sample from our "database"
        if id in sample_db:
            return sample_db[id]
        
        # If sample doesn't exist, raise a 404 Not Found error
        raise HTTPException(status_code=404, detail=f"Sample with ID {id} not found")
    
    async def get_samples(self) -> List[SampleReference]:
        """
        Get a list of all samples
        
        Returns:
            List of sample references
        """
        # Return references to all samples
        return [
            SampleReference(id=sample_id)
            for sample_id in sample_db.keys()
        ] 