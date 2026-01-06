"""
Migration script to rename sequence fields back to counter fields in MongoDB.

This migration renames:
- BatchOrder: patientSequence -> patientCounter, sampleSequence -> sampleCounter
- Institute: batchOrderSequence -> batchOrderCounter

Run this script ONCE after deploying the code changes.

Usage:
    python rename_counters_to_sequences.py
"""

import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient


async def migrate():
    # Get MongoDB connection details from environment or use defaults
    mongo_host = os.getenv("MONGO_HOST", "localhost")
    mongo_port = os.getenv("MONGO_PORT", "27017")
    mongo_user = os.getenv("MONGO_INITDB_ROOT_USERNAME", "")
    mongo_pass = os.getenv("MONGO_INITDB_ROOT_PASSWORD", "")
    mongo_db = os.getenv("MONGO_DB", "cancer_genomics")

    # Build connection string
    if mongo_user and mongo_pass:
        connection_string = f"mongodb://{mongo_user}:{mongo_pass}@{mongo_host}:{mongo_port}"
    else:
        connection_string = f"mongodb://{mongo_host}:{mongo_port}"

    print(f"Connecting to MongoDB at {mongo_host}:{mongo_port}...")
    client = AsyncIOMotorClient(connection_string)
    db = client[mongo_db]

    print(f"Using database: {mongo_db}")

    # Migrate batch_orders collection (reverse: Sequence -> Counter)
    print("\n--- Migrating batch_orders collection ---")
    batch_orders_result = await db.batch_orders.update_many(
        {},
        {"$rename": {
            "patientSequence": "patientCounter",
            "sampleSequence": "sampleCounter"
        }}
    )
    print(f"Batch orders modified: {batch_orders_result.modified_count}")

    # Migrate institutes collection (reverse: Sequence -> Counter)
    print("\n--- Migrating institutes collection ---")
    institutes_result = await db.institutes.update_many(
        {},
        {"$rename": {
            "batchOrderSequence": "batchOrderCounter"
        }}
    )
    print(f"Institutes modified: {institutes_result.modified_count}")

    print("\n=== Migration complete! ===")
    print("\nSummary:")
    print(f"  - Batch orders updated: {batch_orders_result.modified_count}")
    print(f"  - Institutes updated: {institutes_result.modified_count}")

    client.close()


if __name__ == "__main__":
    asyncio.run(migrate())
