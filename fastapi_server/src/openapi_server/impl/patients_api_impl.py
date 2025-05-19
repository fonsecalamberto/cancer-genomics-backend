from typing import List

from fastapi import HTTPException, status
from cancer_genomics_api.apis.patients_api import BasePatientsApi
from cancer_genomics_api.models.patient import Patient
from cancer_genomics_api.models.patient_reference import PatientReference
from openapi_server.impl.odm_models import BatchOrderDocument, PatientDocument


class PatientsApiImpl(BasePatientsApi):
    """
    Implementation of the Patients API
    """
    
    # This is just an example, roles needed for this operation must be updated
    # @require_role(['admin', 'doctor', 'nurse'], "Only admins, doctors and nurses can add patients")
    async def add_new_patient(self, patient: Patient) -> PatientReference:
        """
        Add a new patient to the system
        """
        if patient.batch_order is None or patient.batch_order == []:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Batch Order is None"
            )

        # Get batch order document
        batch_order = await BatchOrderDocument.get(patient.batch_order[0].id)
        patient_count = batch_order.patient_counter or 0

        # Get institute code from batch order
        insti = batch_order.sending_institution
        insti_code = ''.join(s[0].upper() for s in insti.data.name.split(' '))

        # Create new patient
        new_patient = PatientDocument(**dict(
            patient.__dict__,
            patientCode=f'{insti_code}-P-{patient_count:05X}'
        ))

        # Save patient
        result = await new_patient.save()

        # Update batch order counter
        batch_order.patient_counter = patient_count + 1
        await batch_order.save()

        # Create reference
        patient_ref = PatientReference(id=str(result.id), data=result.model_dump())

        return patient_ref
    
    async def get_all_patients(self) -> List[PatientReference]:
        """
        Retrieves all patient data from the system

        Args:
            query (str): The query used when searching the database

        Returns:
            List[Patient]: A list of references to all patients
        """    
        result = await PatientDocument.aggregate([
            {
                "$project": {
                    "id": { "$toString": "$_id" },
                    "data": "$$ROOT"
                }
            }
        ], projection_model=PatientReference).to_list()

        return result
    
    # This is just an example, roles needed for this operation must be updated
    # @require_role(['admin', 'doctor', 'nurse', 'viewer'], "Only admins, doctors, nurses and viewers can view patient information")
    async def get_patient_by_id(self, id: str) -> Patient:
        """
        Get a patient by their ID
        
        Args:
            id: The ID of the patient to retrieve
            
        Returns:
            The patient information
        """
        # Current user is already authenticated and role-checked by the decorator
        # current_user = get_current_user_from_context()
        
        # # Log access for audit purposes
        # print(f"Patient {id} accessed by user: {current_user['id']}")
        
        patient = await PatientDocument.get(id)

        return patient