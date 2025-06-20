from beanie import free_fall_migration, Document
from pydantic import BaseModel, Field, StrictStr
from typing import Optional, Dict, Any
from datetime import datetime

from cancer_genomics_api.models.sample_status import SampleStatus
from cancer_genomics_api.models.sample_type import SampleType


# A more permissive definition for the service object to avoid validation errors
class PermissiveServiceReference(BaseModel):
    id: Optional[str] = None
    data: Optional[Dict[str, Any]] = None

    class Config:
        extra = "allow"


# Old state in DB: sample_collection_date is a datetime object.
# This model represents the document structure before the migration.
class OldSample(BaseModel):
    sample_code: Optional[StrictStr] = Field(default=None, alias="sampleCode")
    status: Optional[str] = None
    sample_type: Optional[str] = Field(default=None, alias="sampleType")
    service: Optional[PermissiveServiceReference] = None
    service_answers: Optional[Dict[str, StrictStr]] = None
    sample_barcode: Optional[StrictStr] = Field(default=None, alias="sampleBarcode")
    sample_collection_date: Optional[datetime] = Field(default=None, alias="sampleCollectionDate")

    class Config:
        arbitrary_types_allowed = True
        extra = "allow"


class OldSampleDocument(Document, OldSample):
    class Settings:
        name = "samples"


# New state for DB: sample_collection_date is a string.
# This model represents the document structure after the migration.
class NewSample(BaseModel):
    sample_code: Optional[StrictStr] = Field(default=None, alias="sampleCode")
    status: Optional[str] = None
    sample_type: Optional[str] = Field(default=None, alias="sampleType")
    service: Optional[PermissiveServiceReference] = None
    service_answers: Optional[Dict[str, StrictStr]] = None
    sample_barcode: Optional[StrictStr] = Field(default=None, alias="sampleBarcode")
    sample_collection_date: Optional[str] = Field(default=None, alias="sampleCollectionDate")

    class Config:
        extra = "allow"


class NewSampleDocument(Document, NewSample):
    class Settings:
        name = "samples"


# We need a dummy Document to anchor the migration, but it won't be used for validation.
class SampleDocument(Document, BaseModel):
    class Settings:
        name = "samples"


class Forward:
    @free_fall_migration(document_models=[SampleDocument])
    async def sample_collection_date_to_str(self, session):
        collection = SampleDocument.get_motor_collection()
        print("--- Running Forward Migration: datetime -> str ---")
        
        updated_count = 0
        async for doc in collection.find({}, session=session):
            doc_id = doc["_id"]
            if "sampleCollectionDate" in doc:
                date_field = doc["sampleCollectionDate"]
                print(f"  [INFO] Doc {doc_id}: Found field with type {type(date_field)} and value '{date_field}'")
                if isinstance(date_field, datetime):
                    new_date_str = date_field.isoformat()
                    result = await collection.update_one(
                        {"_id": doc_id},
                        {"$set": {"sampleCollectionDate": new_date_str}},
                        session=session
                    )
                    if result.modified_count == 1:
                        print(f"    [SUCCESS] Updated doc {doc_id} to string '{new_date_str}'")
                        updated_count += 1
                    else:
                        print(f"    [FAILURE] Failed to update doc {doc_id}")
            else:
                print(f"  [INFO] Doc {doc_id}: Field 'sampleCollectionDate' not found.")

        print(f"--- Finished Forward Migration. Updated {updated_count} documents. ---")


class Backward:
    @free_fall_migration(document_models=[SampleDocument])
    async def sample_collection_date_to_datetime(self, session):
        collection = SampleDocument.get_motor_collection()
        print("--- Running Backward Migration: str -> datetime ---")
        
        updated_count = 0
        async for doc in collection.find({}, session=session):
            doc_id = doc["_id"]
            if "sampleCollectionDate" in doc:
                date_field = doc["sampleCollectionDate"]
                print(f"  [INFO] Doc {doc_id}: Found field with type {type(date_field)} and value '{date_field}'")
                if isinstance(date_field, str):
                    try:
                        new_date_obj = datetime.fromisoformat(date_field.replace("Z", "+00:00"))
                        result = await collection.update_one(
                            {"_id": doc_id},
                            {"$set": {"sampleCollectionDate": new_date_obj}},
                            session=session
                        )
                        if result.modified_count == 1:
                            print(f"    [SUCCESS] Updated doc {doc_id} to datetime '{new_date_obj}'")
                            updated_count += 1
                        else:
                            print(f"    [FAILURE] Failed to update doc {doc_id}")
                    except (ValueError, TypeError):
                        print(f"    [SKIPPED] Doc {doc_id}: Value '{date_field}' is not a valid ISO date string.")
            else:
                print(f"  [INFO] Doc {doc_id}: Field 'sampleCollectionDate' not found.")
                
        print(f"--- Finished Backward Migration. Updated {updated_count} documents. ---")
