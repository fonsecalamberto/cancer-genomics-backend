from typing import List

from fastapi import HTTPException, status
from cancer_genomics_api.apis.patients_api import BasePatientsApi
from cancer_genomics_api.models.patient import Patient
from cancer_genomics_api.models.patient_reference import PatientReference
from openapi_server.impl.odm_models import BatchOrderDocument, PatientDocument, SampleDocument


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

        # Update batch order counter (for code generation)
        batch_order.patient_counter = patient_count + 1
        await batch_order.save()

        # Create reference
        patient_ref = PatientReference(id=str(result.id), data=result.model_dump())

        return patient_ref
    
    async def get_all_patients(self) -> List[PatientReference]:
        """
        Retrieves all patient data from the system with their samples
        
        Returns:
            List[PatientReference]: A list of references to all patients with their samples
        """    
        result = await PatientDocument.aggregate([
            {
                "$lookup": {
                    "from": "samples",
                    "let": {"sample_ids": {
                        "$map": {
                            "input": {"$ifNull": ["$samples", []]},
                            "as": "sample",
                            "in": {"$toObjectId": "$$sample.id"}
                        }
                    }},
                    "pipeline": [
                        {
                            "$match": {
                                "$expr": {"$in": ["$_id", "$$sample_ids"]}
                            }
                        }
                    ],
                    "as": "sample_docs"
                }
            },
            {
                "$addFields": {
                    "samples": {
                        "$map": {
                            "input": "$sample_docs",
                            "as": "sample",
                            "in": {
                                "id": {"$toString": "$$sample._id"},
                                "data": "$$sample"
                            }
                        }
                    }
                }
            },
            {
                "$project": {
                    "id": {"$toString": "$_id"},
                    "data": {
                        "$mergeObjects": [
                            "$$ROOT",
                            {"samples": {"$ifNull": ["$samples", []]}}
                        ]
                    }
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

    async def delete_patient(self, id: str) -> dict:
        """
        Delete a patient and all associated samples and remove patient from any batch orders
        """
        try:
            # Get the patient
            patient = await PatientDocument.get(id)
            if not patient:
                raise HTTPException(status_code=404, detail=f"Patient with id {id} not found")

            deleted_samples = 0
            # Delete associated samples
            if hasattr(patient, 'samples') and patient.samples:
                for sample_ref in patient.samples:
                    try:
                        sample = await SampleDocument.get(sample_ref.id)
                        if sample:
                            await sample.delete()
                            deleted_samples += 1
                    except Exception as e:
                        print(f"Error deleting sample {sample_ref.id}: {str(e)}")

            # Remove patient references from batch orders
            batches_updated = 0
            batch_orders = await BatchOrderDocument.find({"patients.id": id}).to_list(None)
            for bo in batch_orders:
                try:
                    # filter out the patient reference
                    original_len = len(bo.patients or [])
                    bo.patients = [p for p in (bo.patients or []) if p.id != id]
                    if len(bo.patients) != original_len:
                        # Note: Do NOT decrement patient_counter here.
                        # patient_counter is for code generation only, not item counting.
                        # Decrementing would cause code reuse which breaks external references.
                        await bo.save()
                        batches_updated += 1
                except Exception as e:
                    print(f"Error updating batch order {bo.id}: {str(e)}")
                    continue

            # Delete the patient document
            await patient.delete()

            return {
                "message": "Patient deleted successfully",
                "id": id,
                "deleted_samples": deleted_samples,
                "batches_updated": batches_updated
            }

        except HTTPException:
            raise
        except Exception as e:
            print(f"Error deleting patient: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Internal server error while deleting patient: {str(e)}"
            )