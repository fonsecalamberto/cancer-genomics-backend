from beanie import free_fall_migration, Document
from pydantic import BaseModel

class SampleDocument(Document, BaseModel):
    class Settings:
        name = "samples"

class Forward:
    @free_fall_migration(document_models=[SampleDocument])
    async def no_op(self, session):
        print("Skipping obsolete migration 20250620151135 (string->datetime).")
        pass

class Backward:
    @free_fall_migration(document_models=[SampleDocument])
    async def no_op(self, session):
        print("Skipping obsolete migration 20250620151135 (string->datetime) backward.")
        pass
