from typing import Dict, List
from uuid import uuid4

from cancer_genomics_api.apis.patients_api_base import BasePatientsApi
from cancer_genomics_api.models.patient import Patient
from cancer_genomics_api.models.patient_reference import PatientReference

# Simple in-memory database for demonstration
patient_db: Dict[str, Patient] = {}

class PatientsApiImpl(BasePatientsApi):
    """
    Implementation of the Patients API
    """
    
    async def add_new_patient(self, patient: Patient) -> PatientReference:
        """
        Add a new patient to the system
        
        Args:
            patient: Patient information to add
            
        Returns:
            A reference to the created patient
        """
        # Generate a unique ID for the patient
        patient_id = str(uuid4())
        
        # Store the patient in our "database"
        patient_db[patient_id] = patient
        
        # Return a reference to the created patient
        return PatientReference(id=patient_id)
    
    async def get_patient_by_id(self, id: str) -> Patient:
        """
        Get a patient by their ID
        
        Args:
            id: The ID of the patient to retrieve
            
        Returns:
            The patient information
        """
        # Return the patient from our "database"
        if id in patient_db:
            return patient_db[id]
        
        # If patient doesn't exist, create a dummy one for demonstration
        # In a real implementation, this would raise a 404 Not Found error
        return Patient(
            patient_code=f"HOSP-{id[:8]}",
            first_name="John",
            last_name="Doe",
            sex="Male"
        ) 