from beanie import free_fall_migration, Document
from src.openapi_server.impl.odm_models import BatchOrder as BatchOrderDocument

# --- Migration: Simplify BatchOrder Status to 4 Values ---
#
# This migration simplifies the BatchOrder status to only 4 values:
# DRAFT, ORDERED, CONFIRMED, COMPLETE
#
# Changes:
# - Removed values: 'FOR_INSPECTION', 'FOR_PROCESSING'
# - Kept values: 'DRAFT', 'ORDERED', 'CONFIRMED', 'COMPLETE'
#
# Migration logic:
# - FOR_INSPECTION -> CONFIRMED
# - FOR_PROCESSING -> CONFIRMED
# - DRAFT, ORDERED, CONFIRMED, COMPLETE remain unchanged
#
# -------------------------


class Forward:
    @free_fall_migration(document_models=[BatchOrderDocument])
    async def forward_migration_logic(self, session):
        """
        Update BatchOrder documents to use simplified 4-status enum.
        Maps all intermediate statuses to CONFIRMED.
        """
        collection = BatchOrderDocument.get_motor_collection()

        # Map old status values to new simplified statuses
        status_mapping = {
            'FOR_INSPECTION': 'CONFIRMED', # All intermediate stages become CONFIRMED
            'FOR_PROCESSING': 'CONFIRMED', # All intermediate stages become CONFIRMED
        }

        # Update documents with old status values
        for old_status, new_status in status_mapping.items():
            result = await collection.update_many(
                {"status": old_status},
                {"$set": {"status": new_status}},
                session=session
            )
            if result.modified_count > 0:
                print(f"Updated {result.modified_count} BatchOrder documents: {old_status} -> {new_status}")

        print("Forward migration completed: BatchOrder status simplified to DRAFT, ORDERED, CONFIRMED, COMPLETE")


class Backward:
    @free_fall_migration(document_models=[BatchOrderDocument])
    async def backward_migration_logic(self, session):
        """
        Rollback BatchOrder documents to previous status values.
        Note: This is a best-effort rollback as we cannot perfectly restore
        the original values without additional metadata.
        """
        collection = BatchOrderDocument.get_motor_collection()

        # For rollback, we'll map CONFIRMED back to FOR_PROCESSING
        # Note: This is not a perfect reversal as we lose information about
        # whether it was originally FOR_INSPECTION or FOR_PROCESSING
        status_mapping = {
            'CONFIRMED': 'FOR_PROCESSING' # Revert CONFIRMED to FOR_PROCESSING (best guess)
        }

        # Update documents to old status values
        for new_status, old_status in status_mapping.items():
            result = await collection.update_many(
                {"status": new_status},
                {"$set": {"status": old_status}},
                session=session
            )
            if result.modified_count > 0:
                print(f"Rolled back {result.modified_count} BatchOrder documents: {new_status} -> {old_status}")

        print("Backward migration completed: BatchOrder status rolled back to previous enum")
