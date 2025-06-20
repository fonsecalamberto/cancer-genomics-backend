from datetime import datetime
from typing import List
from fastapi import HTTPException
from typing_extensions import Annotated
from uuid import uuid4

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
            batchCode=f'{insti_code}-BOID-{batch_number:05X}',
            status="DRAFT",
            orderCount=0,
            dateUpdated=datetime.now().isoformat()
        ))

        # Save batch
        result = await new_batch.save()
        
        # Update institute counter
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

        # Update batch order counter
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
        Get a batch order by its ID

        Args:
            id (str): The ID of the batch order to retrieve

        Returns:
            BatchOrder: The batch order information
        """
        result = await BatchOrderDocument.get(id)

        return result
    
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
            {
                '$set': {
                    'sendingInstitution.data': '$sendingInstitutionData'
                }
            },
            {
                "$project": {
                    "id": { "$toString": "$_id" },
                    "data": "$$ROOT"
                }
            }
        ], projection_model=BatchOrderReference).to_list()

        return result
    
    async def get_patients_by_batch(self, id: str) -> List[PatientReference]:
        #batch = await BatchOrderDocument.get(id)
        #patients = list({order.patient for order in batch.order})

        # Get batch order document
        batch_order = await BatchOrderDocument.get(id)

        # Get PatientsReferences from batch order
        patient_refs = batch_order.patients

        results = []

        for patient_ref in patient_refs:
            patient = await PatientDocument.get(patient_ref.id)
            results.append(PatientReference(id=str(patient.id), data=patient.model_dump()))

        return results
    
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
        batch.status = update_batch_order_status_request.status
        updated_batch = await batch.save()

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


        # Create one order for each patient in the batch
        if batch_order.patients is None:
            raise HTTPException(status_code=400, detail="Batch order has no patients")
        else:
            print("Creating orders for patients:", batch_order.patients)
            # Check if all patients have at least one sample
            for patient_ref in batch_order.patients:
                patient = await PatientDocument.get(patient_ref.id)
                if not patient or not patient.samples:
                    raise HTTPException(status_code=400, detail=f"Patient {patient_ref.id} has no samples")

            for patient_ref in batch_order.patients:
                patient = await PatientDocument.get(patient_ref.id)
                print("Patient:", patient)
                if patient and patient.samples:
                    print("Patient samples:", patient.samples)
                    # Get the first sample to generate order code and get service
                    first_sample_doc = await SampleDocument.get(patient.samples[0].id)
                    
                    if first_sample_doc and first_sample_doc.sample_code:
                        order_code = first_sample_doc.sample_code[:-5] + 'O' + first_sample_doc.sample_code[-4:]
                        
                        new_order = OrderDocument(
                            orderCode=order_code,
                            sample=patient.samples,
                            patient=patient_ref,
                            service=first_sample_doc.service,
                            status="DRAFT",
                            batchOrder=BatchOrderReference(id=id)
                        )
                        await new_order.save()
                        print("Order created:", new_order)

        # Update the status of the batch order
        batch_order.status = "ORDERED"
        updated_batch = await batch_order.save()

        # Create and return reference
        batch_ref = BatchOrderReference(
            id=str(updated_batch.id),
            data=updated_batch.model_dump()
        )
        
        return batch_ref

    async def add_new_sample_to_patient(self, batch_order_id: str, patient_id: str, sample: Sample) -> SampleReference:
        """
        Add a new sample to a patient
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

        # Get sample counter
        sample_count = await SampleDocument.find({"patient.id": patient_id}).count()

        # Create new sample
        new_sample = SampleDocument(**dict(
            sample.__dict__,
            sample_code=f'{batch_order.batch_code}-S-{sample_count:03X}', 
            status='FOR RECEIVING'
        ))

        # Save sample
        result = await new_sample.save()

        # Add sample to patient
        patient.samples.append(SampleReference(id=str(result.id)))
        await patient.save()

        # Increment sample counter
        batch_order.sample_counter = sample_count + 1
        await batch_order.save()    

        # Create reference
        sample_ref = SampleReference(id=str(result.id), data=result.model_dump())

        return sample_ref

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