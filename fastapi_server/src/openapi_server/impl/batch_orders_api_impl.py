from datetime import datetime
from typing import List
import asyncio  # Add this import
from fastapi import HTTPException
from typing_extensions import Annotated
from uuid import uuid4
from bson import ObjectId  # Add this import at the top

from pydantic import Field, StrictStr
from cancer_genomics_api.apis.batch_orders_api import BaseBatchOrdersApi
from cancer_genomics_api.models.batch_order import BatchOrder
from cancer_genomics_api.models.batch_order_reference import BatchOrderReference
from cancer_genomics_api.models.patient_reference import PatientReference
from cancer_genomics_api.models.patient import Patient
from cancer_genomics_api.models.update_batch_order_status_request import UpdateBatchOrderStatusRequest
from cancer_genomics_api.models.sample import Sample
from cancer_genomics_api.models.sample_reference import SampleReference
from openapi_server.impl.odm_models import BatchOrderDocument, InstituteDocument, PatientDocument, SampleDocument, OrderDocument

class BatchOrdersApiImpl(BaseBatchOrdersApi):
    """
    Implementation of the Batch Orders API
    """

    async def add_new_batch(self, batch_order: BatchOrder) -> BatchOrderReference:
        """
        Add a new batch order to the system

        Args:
            batch_order (BatchOrder): Batch Order information to add

        Returns:
            BatchOrderReference: A reference to the created batch order
        """
        # Get institute document first
        institute = await InstituteDocument.get(batch_order.sending_institution.id)
        batch_number = institute.batch_order_counter or 0

        insti = batch_order.sending_institution

        if insti is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Institution not found"
            )
        elif insti.data is None:
            # Fetch institution using insti.id
            data = await InstituteDocument.get(insti.id)
            if data is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Institution not found"
                )
            else:
                insti_code = ''.join(s[0].upper() for s in data.name.split(' '))
        else:
            insti_code = ''.join(s[0].upper() for s in insti.data.name.split(' '))

        # clean batch_order.sending_institution.data
        batch_order.sending_institution.data = None

        # Create new batch
        new_batch = BatchOrderDocument(**dict(
            batch_order.__dict__,
            patients=[],
            patient_counter=0,
            sample_counter=0,
            batchCode=f'{insti_code}-BOID-{batch_number:05X}',
            status="DRAFT",
            orderCount=0,
            dateUpdated=datetime.now().isoformat()
        ))

        # Save batch
        result = await new_batch.save()
        
        # Update institute counter (for code generation)
        institute.batch_order_counter = batch_number + 1
        await institute.save()

        # Create reference
        batch_ref = BatchOrderReference(id=str(result.id), data=result.model_dump())
        
        return batch_ref

    async def add_patient_to_batch(self, id: str, patient: Patient) -> PatientReference:
        """
        Add a new patient to a batch order
        """
        # if patient.batch_order is None or patient.batch_order == []:
        # raise HTTPException(
        #     status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        #     detail="Batch Order is None"
        # )

        # Get batch order document
        batch_order = await BatchOrderDocument.get(id)
        patient_count = batch_order.patient_counter or 0

        # Get institute code from batch order
        insti = batch_order.sending_institution

        if insti is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Institution not found"
            )
        elif insti.data is None:
            # Fetch institution using insti.id
            data = await InstituteDocument.get(insti.id)
            if data is None:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Institution not found"
                )
            else:
                insti_code = ''.join(s[0].upper() for s in data.name.split(' '))
        else:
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

        # Define patients if not defined
        if batch_order.patients is None:
            batch_order.patients = []

        # Add PatientReference to batch order
        batch_order.patients.append(PatientReference(id=str(result.id)))

        await batch_order.save()

        # Create reference
        patient_ref = PatientReference(id=str(result.id), data=result.model_dump())

        return patient_ref
    
    async def get_batch_by_id(self, id: str) -> BatchOrder:
        """
        Get a batch order by its ID with institute data

        Args:
            id (str): The ID of the batch order to retrieve

        Returns:
            BatchOrder: The batch order information with institute data
        """
        result = await BatchOrderDocument.aggregate([
            {
                '$match': {
                    '_id': ObjectId(id)
                }
            },
            {
                '$lookup': {
                    'from': 'institutes',
                    'let': { 'inst_id_str': '$sendingInstitution.id' },
                    'pipeline': [
                        { '$match':
                            { '$expr':
                                { '$eq': [ { '$toString': '$_id' }, '$$inst_id_str' ] }
                            }
                        }
                    ],
                    'as': 'sendingInstitutionData'
                }
            },
            {
                '$unwind': {
                    'path': '$sendingInstitutionData',
                    'preserveNullAndEmptyArrays': True
                }
            },
            # Lookup patients to count samples
            {
                '$lookup': {
                    'from': 'patients',
                    'let': { 'patient_ids': {
                        '$map': {
                            'input': { '$ifNull': ['$patients', []] },
                            'as': 'p',
                            'in': { '$toObjectId': '$$p.id' }
                        }
                    }},
                    'pipeline': [
                        { '$match': { '$expr': { '$in': ['$_id', '$$patient_ids'] } } },
                        { '$project': { 'sampleCount': { '$size': { '$ifNull': ['$samples', []] } } } }
                    ],
                    'as': 'patientDocs'
                }
            },
            {
                '$set': {
                    'sendingInstitution.data': '$sendingInstitutionData',
                    # Compute actual counts
                    'patientCount': { '$size': { '$ifNull': ['$patients', []] } },
                    'sampleCount': { '$sum': '$patientDocs.sampleCount' }
                }
            },
            {
                '$unset': ['patientDocs', 'sendingInstitutionData']
            }
        ]).to_list()

        if not result or len(result) == 0:
            raise HTTPException(status_code=404, detail="Batch order not found")

        return BatchOrder(**result[0])
    
    async def get_batch_orders(self) -> List[BatchOrderReference]:
        result = await BatchOrderDocument.aggregate([
            {
                '$lookup': {
                    'from': 'institutes',
                    'let': { 'inst_id_str': '$sendingInstitution.id' },
                    'pipeline': [
                        { '$match':
                            { '$expr':
                                { '$eq': [ { '$toString': '$_id' }, '$$inst_id_str' ] }
                            }
                        }
                    ],
                    'as': 'sendingInstitutionData'
                }
            },
            {
                '$unwind': {
                    'path': '$sendingInstitutionData',
                    'preserveNullAndEmptyArrays': True
                }
            },
            # Lookup patients to count samples
            {
                '$lookup': {
                    'from': 'patients',
                    'let': { 'patient_ids': {
                        '$map': {
                            'input': { '$ifNull': ['$patients', []] },
                            'as': 'p',
                            'in': { '$toObjectId': '$$p.id' }
                        }
                    }},
                    'pipeline': [
                        { '$match': { '$expr': { '$in': ['$_id', '$$patient_ids'] } } },
                        { '$project': { 'sampleCount': { '$size': { '$ifNull': ['$samples', []] } } } }
                    ],
                    'as': 'patientDocs'
                }
            },
            {
                '$set': {
                    'sendingInstitution.data': '$sendingInstitutionData',
                    # Compute actual counts
                    'patientCount': { '$size': { '$ifNull': ['$patients', []] } },
                    'sampleCount': { '$sum': '$patientDocs.sampleCount' }
                }
            },
            {
                '$unset': ['patientDocs', 'sendingInstitutionData']
            },
            {
                "$project": {
                    "id": { "$toString": "$_id" },
                    "data": "$$ROOT"
                }
            }
        ], projection_model=BatchOrderReference).to_list()

        # Debug: Print sampleCount for each batch order
        for batch in result:
            batch_code = getattr(batch.data, 'batchCode', 'unknown') if batch.data else 'unknown'
            sample_count = getattr(batch.data, 'sampleCount', 'missing') if batch.data else 'missing'
            print(f"[DEBUG] Batch {batch_code}: sampleCount = {sample_count}")

        return result
    
    async def get_patients_by_batch(self, id: str) -> List[PatientReference]:
        """
        Get all patients for a batch order with their samples using aggregation
        """
        try:
            # First get the batch order to verify it exists
            batch_order = await BatchOrderDocument.get(id)
            if not batch_order:
                raise HTTPException(
                    status_code=404,
                    detail=f"Batch order with id {id} not found"
                )

            # Get patient IDs from batch order
            patient_ids = [ObjectId(p.id) for p in batch_order.patients] if batch_order.patients else []
            
            # Perform aggregation to get patients with their samples
            patients = await PatientDocument.get_motor_collection().aggregate([
                {
                    '$match': {
                        '_id': {'$in': patient_ids}
                    }
                },
                {
                    '$lookup': {
                        'from': 'samples',
                        'let': {'sample_ids': {'$map': {
                            'input': '$samples',
                            'as': 'sample',
                            'in': {'$toObjectId': '$$sample.id'}
                        }}},
                        'pipeline': [
                            {
                                '$match': {
                                    '$expr': {
                                        '$in': ['$_id', '$$sample_ids']
                                    }
                            }
                        }
                        ],
                        'as': 'sample_docs'
                    }
                },
                {
                    '$addFields': {
                        'samples': {
                            '$map': {
                                'input': '$sample_docs',
                                'as': 'sample',
                                'in': {
                                    'id': {'$toString': '$$sample._id'},
                                    'data': '$$sample'
                                }
                            }
                        }
                    }
                },
                {
                    '$project': {
                        '_id': 1,
                        'firstName': 1,
                        'lastName': 1,
                        'middleName': 1,
                        'suffix': 1,
                        'birthDate': 1,
                        'sex': 1,
                        'patientCode': 1,
                        'samples': 1
                    }
                }
            ]).to_list(None)

            # Convert to PatientReference objects
            return [
                PatientReference(
                    id=str(patient['_id']),
                    data=patient
                ) for patient in patients
            ]

        except Exception as e:
            print(f"Error in get_patients_by_batch: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def update_batch_order_status(self, id: str, update_batch_order_status_request: UpdateBatchOrderStatusRequest) -> BatchOrderReference:
        """
        Update the status of a specific batch order

        Args:
            id: The batch order ID
            update_batch_order_status_request: The new status

        Returns:
            BatchOrderReference: Updated batch order reference
        """
        # First get the batch order
        batch = await BatchOrderDocument.get(id)
        if not batch:
            raise HTTPException(status_code=404, detail="Batch order not found")

        # Update the status
        new_status = update_batch_order_status_request.status
        batch.status = new_status
        updated_batch = await batch.save()
        print(f"[BATCH-ORDER] BatchOrder {id} status updated to {new_status}")

        # Create and return reference
        batch_ref = BatchOrderReference(
            id=str(updated_batch.id),
            data=updated_batch.model_dump()
        )

        return batch_ref

    async def submit_batch_order(self, id: str) -> BatchOrderReference:
        """
        Submit a batch order
        """
        # Get the batch order document
        batch_order = await BatchOrderDocument.get(id)
        if not batch_order:
            raise HTTPException(status_code=404, detail=f"Batch order with id {id} not found")

        # Ensure there are patients
        if not batch_order.patients:
            raise HTTPException(status_code=400, detail="Batch order has no patients")

        # Verify every patient has at least one sample
        for patient_ref in batch_order.patients:
            patient = await PatientDocument.get(patient_ref.id)
            if not patient or not patient.samples:
                raise HTTPException(status_code=400, detail=f"Patient {patient_ref.id} has no samples")

        # Ensure we have a counter field
        # prefer snake_case field names if present, fall back to camelCase if present,
        # otherwise initialize snake_case 'order_count' in DB and reload the document.
        batch_data = batch_order.model_dump()
        if 'order_count' in batch_data:
            if batch_data.get('order_count') is None:
                batch_order.order_count = 0
        elif 'orderCount' in batch_data:
            if batch_data.get('orderCount') is None:
                batch_order.orderCount = 0
        else:
            # ensure DB has a concrete counter field (snake_case) so we don't try to set unknown attrs
            col = BatchOrderDocument.get_motor_collection()
            await col.update_one({'_id': ObjectId(id)}, {'$set': {'order_count': 0}})
            batch_order = await BatchOrderDocument.get(id)

        created_orders = 0

        # Create one order per sample across all patients
        for patient_ref in batch_order.patients:
            patient = await PatientDocument.get(patient_ref.id)
            if not patient or not patient.samples:
                continue

            for sample_ref in patient.samples:
                sample_doc = await SampleDocument.get(sample_ref.id)
                if not sample_doc:
                    continue

                # Skip if an order for this sample in this batch already exists
                existing = await OrderDocument.find({"batchOrder.id": id, "samples.id": str(sample_doc.id)}).to_list(None)
                if existing:
                    continue

                # Prefer deriving order code from sample_code if present
                sample_code = getattr(sample_doc, "sample_code", None) or getattr(sample_doc, "sampleCode", None)
                if sample_code and "-S-" in sample_code:
                    order_code = sample_code.replace("-S-", "-O-")
                else:
                    # fallback to using batch order counter
                    order_idx = batch_order.orderCount or 0
                    order_code = f"{batch_order.batch_code}-O-{order_idx:05X}"
                    batch_order.orderCount = order_idx + 1

                order_doc = OrderDocument(
                    orderCode=order_code,
                    status="DRAFT",
                    service=getattr(sample_doc, "service", getattr(batch_order, "service", None)),
                    patient=patient_ref,
                    batchOrder=BatchOrderReference(id=id),
                    samples=[{"id": str(sample_doc.id)}],
                    fileKey=None
                )
                await order_doc.save()
                created_orders += 1

        # mark batch as ordered and save counters
        batch_order.status = "ORDERED"
        await batch_order.save()

        # return updated batch reference
        updated_batch = await BatchOrderDocument.get(id)
        batch_ref = BatchOrderReference(
            id=str(updated_batch.id),
            data=updated_batch.model_dump()
        )
        return batch_ref

    async def add_new_sample_to_patient(self, batch_order_id: str, patient_id: str, sample: Sample) -> SampleReference:
        """
        Add a new sample to a patient
        """
        try:
            # Get batch order and patient concurrently
            batch_order, patient = await asyncio.gather(
                BatchOrderDocument.get(batch_order_id),
                PatientDocument.get(patient_id)
            )

            if not batch_order:
                raise HTTPException(status_code=404, detail=f"Batch order {batch_order_id} not found")
            if not patient:
                raise HTTPException(status_code=404, detail=f"Patient {patient_id} not found")

            # Get current sample counter or initialize to 0
            sample_counter = batch_order.sample_counter or 0

            # Create new sample with incremented counter
            new_sample = SampleDocument(**dict(
                sample.__dict__,
                sample_code=f'{batch_order.batch_code}-S-{sample_counter:05X}',  # Changed from sampleCode to sample_code
                status='FOR RECEIVING',
                patient=PatientReference(id=patient_id)
            ))

            # Initialize patient.samples if it doesn't exist
            if not hasattr(patient, 'samples') or patient.samples is None:
                patient.samples = []

            # Save sample
            result = await new_sample.save()

            # Add sample to patient
            patient.samples.append(SampleReference(id=str(result.id)))
            await patient.save()

            # Increment and save the counter (for code generation)
            batch_order.sample_counter = sample_counter + 1
            await batch_order.save()

            print(f"Created sample with code: {new_sample.sample_code}")  # Changed from sampleCode to sample_code
            print(f"Updated sample counter for batch {batch_order_id}: {batch_order.sample_counter}")

            # Create reference
            sample_ref = SampleReference(id=str(result.id), data=result.model_dump())

            return sample_ref

        except Exception as e:
            print(f"Error adding sample: {str(e)}")
            raise HTTPException(status_code=500, detail=str(e))
    
    async def get_patient_samples(self, batch_order_id: str, patient_id: str) -> List[Sample]:
        """
        Get all samples for a patient
        """
        patient = await PatientDocument.get(patient_id)
        if not patient:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Patient with id {patient_id} not found"
            )

        # Get batch order document
        batch_order = await BatchOrderDocument.get(batch_order_id)
        if not batch_order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Batch order with id {batch_order_id} not found"
            )

        # Get samples from patient
        samples = patient.samples

        results = []

        for sample_ref in samples:
            sample = await SampleDocument.get(sample_ref.id)
            if sample:
                results.append(sample)

        return results
    
    async def delete_patient_sample(self, batch_order_id: str, patient_id: str, sampleCode: str) -> dict:
        """
        Delete a sample from a patient in a batch order using sample code
    
        Args:
            batch_order_id (str): Batch order ID
            patient_id (str): Patient ID
            sampleCode (str): Sample code to delete
        
        Returns:
            dict: Success message with details
        """
        try:
            # Get batch order and patient
            batch_order = await BatchOrderDocument.get(batch_order_id)
            if not batch_order:
                raise HTTPException(status_code=404, detail=f"Batch order {batch_order_id} not found")

            patient = await PatientDocument.get(patient_id)
            if not patient:
                raise HTTPException(status_code=404, detail=f"Patient {patient_id} not found")

            # Check if patient has samples
            if not hasattr(patient, 'samples') or patient.samples is None:
                raise HTTPException(status_code=400, detail="Patient has no samples")

            # Find sample by sampleCode
            sample = await SampleDocument.find_one({"sampleCode": sampleCode})
            if not sample:
                raise HTTPException(status_code=404, detail=f"Sample with code {sampleCode} not found")

            # Check if sample exists in patient's samples
            if not any(s.id == str(sample.id) for s in patient.samples):
                raise HTTPException(status_code=404, detail=f"Sample {sampleCode} not found in patient's samples")

            print(f"Deleting sample {sampleCode} from patient {patient_id} in batch {batch_order_id}")

            # Remove sample reference from patient's samples array
            patient.samples = [s for s in patient.samples if s.id != str(sample.id)]
            await patient.save()

            # Delete the sample document
            await sample.delete()

            # Note: Do NOT decrement batch_order.sample_counter here.
            # sample_counter is for code generation only, not item counting.
            # Decrementing would cause code reuse which breaks external references.

            return {
                "message": "Sample deleted successfully",
                "sampleCode": sampleCode,
                "patient_id": patient_id,
                "batch_order_id": batch_order_id
            }

        except HTTPException:
            raise
        except Exception as e:
            print(f"Error deleting sample: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail=f"Internal server error while deleting sample: {str(e)}"
            )
    
    async def delete_batch_order(self, id: str) -> dict:
        """
        Delete a batch order and its associated data
    
        Args:
            id (str): The ID of the batch order to delete
    
        Returns:
            dict: Success message with batch order ID
        """
        try:
            # Get the batch order
            batch_order = await BatchOrderDocument.get(id)
            if not batch_order:
                raise HTTPException(status_code=404, detail=f"Batch order {id} not found")

            # Check if batch order can be deleted
            if batch_order.status != "DRAFT":
                raise HTTPException(
                    status_code=400, 
                    detail="Cannot delete batch order - only DRAFT status can be deleted"
                )

            deleted_counts = {
                "samples": 0,
                "patients": 0,
                "orders": 0
            }

            # Delete associated patients and their samples
            if batch_order.patients:
                for patient_ref in batch_order.patients:
                    try:
                        patient = await PatientDocument.get(patient_ref.id)
                        if patient:
                            # Delete all samples associated with this patient
                            if patient.samples:
                                for sample_ref in patient.samples:
                                    try:
                                        sample = await SampleDocument.get(sample_ref.id)
                                        if sample:
                                            await sample.delete()
                                            deleted_counts["samples"] += 1
                                    except Exception as e:
                                        print(f"Error deleting sample {sample_ref.id}: {str(e)}")
                                        continue
                        
                            # Delete the patient
                            await patient.delete()
                            deleted_counts["patients"] += 1
                    except Exception as e:
                        print(f"Error deleting patient {patient_ref.id}: {str(e)}")
                        continue

            # Delete associated orders
            try:
                orders = await OrderDocument.find({"batchOrder.id": id}).to_list(None)
                for order in orders:
                    await order.delete()
                    deleted_counts["orders"] += 1
            except Exception as e:
                print(f"Error deleting orders: {str(e)}")

            # Finally, delete the batch order
            await batch_order.delete()

            success_message = {
                "message": f"Batch order deleted successfully with {deleted_counts['patients']} patients, {deleted_counts['samples']} samples, and {deleted_counts['orders']} orders",
                "id": id,
                "deleted": deleted_counts
            }

            print(f"Deletion complete: {success_message}")
            return success_message

        except HTTPException as he:
            raise he
        except Exception as e:
            error_msg = f"Error deleting batch order: {str(e)}"
            print(error_msg)
            raise HTTPException(status_code=500, detail=error_msg)

