from beanie import free_fall_migration, Document
from pydantic import BaseModel
from src.openapi_server.impl.odm_models import BatchOrder as BatchOrderDocument

# --- Migration: Update BatchOrder Status Enum ---
#
# This migration updates the status field in BatchOrder documents
# to align with the new OrderStatus enum values.
#
# Changes:
# - Removed values: 'ORDERED', 'CONFIRMED', 'PROCESSING'
# - Added value: 'FAILED'
# - Kept values: 'DRAFT', 'FOR_INSPECTION', 'FOR_PROCESSING', 'FOR_APPROVAL', 'COMPLETE'
#
# -------------------------


class Forward:
    @free_fall_migration(document_models=[BatchOrderDocument])
    async def forward_migration_logic(self, session):
        """
        Update BatchOrder documents to handle new OrderStatus enum values.
        Maps removed enum values to appropriate new values.
        """
        collection = BatchOrderDocument.get_motor_collection()
        
        # Map old status values to new ones based on workflow logic
        # ORDERED -> early stage, likely similar to DRAFT waiting for inspection
        # CONFIRMED -> confirmed for processing after inspection
        # PROCESSING -> actively being processed
        status_mapping = {
            'ORDERED': 'FOR_INSPECTION',      # ORDERED was likely post-DRAFT, ready for inspection
            'CONFIRMED': 'FOR_PROCESSING',    # CONFIRMED was likely post-inspection, ready to process
            'PROCESSING': 'FOR_PROCESSING'    # PROCESSING maps directly to FOR_PROCESSING
        }
        
        # Update documents with old status values
        for old_status, new_status in status_mapping.items():
            result = await collection.update_many(
                {"status": old_status},
                {"$set": {"status": new_status}},
                session=session
            )
            if result.modified_count > 0:
                print(f"Updated {result.modified_count} documents: {old_status} -> {new_status}")
        
        print("Forward migration completed: BatchOrder status enum updated")


class Backward:
    @free_fall_migration(document_models=[BatchOrderDocument])
    async def backward_migration_logic(self, session):
        """
        Rollback BatchOrder documents to previous OrderStatus enum values.
        Note: This is a best-effort rollback as we cannot perfectly restore
        the original values without additional metadata.
        """
        collection = BatchOrderDocument.get_motor_collection()
        
        # For rollback, we'll map some statuses back
        # Note: This is not a perfect reversal as we lose information
        status_mapping = {
            'FOR_INSPECTION': 'ORDERED',      # Revert FOR_INSPECTION to ORDERED
            'FOR_PROCESSING': 'CONFIRMED',    # Revert FOR_PROCESSING to CONFIRMED
            'FAILED': 'DRAFT'                 # Map FAILED to DRAFT as it didn't exist before
        }
        
        # Update documents to old status values
        for new_status, old_status in status_mapping.items():
            result = await collection.update_many(
                {"status": new_status},
                {"$set": {"status": old_status}},
                session=session
            )
            if result.modified_count > 0:
                print(f"Rolled back {result.modified_count} documents: {new_status} -> {old_status}")
        
        print("Backward migration completed: BatchOrder status enum rolled back")
