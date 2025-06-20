## Database Migrations

This project uses Beanie's built-in migration system.

### Prerequisites

Before running migration commands, ensure you are in the `backend/fastapi_server` directory and have activated the virtual environment:

```bash
source env/bin/activate
```

### Creating a new migration

To create a new migration, run the following command:

```bash
beanie new-migration -n <migration_name> -p migrations
```

This will create a new migration file in the `migrations` directory.

### Applying migrations

To apply migrations, you must set the `PYTHONPATH` and run the `beanie migrate` command:

```bash
PYTHONPATH=src beanie migrate -uri <your_mongodb_uri> -db <your_db_name> -p migrations
```

**Note:** If you are using a standalone MongoDB instance (not a replica set), you must add the `--no-use-transaction` flag:
```bash
PYTHONPATH=src beanie migrate -uri <your_mongodb_uri> -db <your_db_name> -p migrations --no-use-transaction
```

For the local development environment, the command is:
```bash
PYTHONPATH=src beanie migrate -uri "mongodb://root:password@localhost:27017" -db "cancer-genomics" -p migrations --no-use-transaction
```

### Important: `iterative_migration` vs `free_fall_migration`

Beanie offers two main ways to write migrations:

*   `@iterative_migration`: This method is convenient and works well when your data is consistent. It automatically reads documents into Pydantic models, which you can then modify. **However, if a document in the database fails Pydantic validation (e.g., has an unexpected field or data type), Beanie will silently skip that document.** This can lead to partial, incomplete migrations that are difficult to debug.

*   `@free_fall_migration`: This is a more robust and generally recommended approach. It gives you direct access to the database driver (Motor), allowing you to write raw database queries. This bypasses Pydantic validation on reads, ensuring that your migration script processes **every single document** in the collection, regardless of its structure.

For this project, we recommend using **`@free_fall_migration`** to ensure migrations are safe and predictable.

### Example: Changing a Field Type (The Robust Way)

Here's how to create a migration to change the `sample_collection_date` field in the `Sample` model from a `string` to a `datetime` object using the robust `free_fall` method.

1.  **Update the Pydantic model:**
    In `src/cancer_genomics_api/models/sample.py`, change the type of `sample_collection_date` and import `datetime`.

    ```python
    # src/cancer_genomics_api/models/sample.py
    # ...
    from datetime import datetime
    # ...
    class Sample(BaseModel):
        # ...
        sample_collection_date: Optional[datetime] = Field(default=None, read_only=True, alias="sampleCollectionDate")
        # ...
    ```

2.  **Create the migration file:**
    ```bash
    beanie new-migration -n sample_collection_date_to_datetime -p migrations
    ```

3.  **Write the migration logic:**
    In the new migration file, use `@free_fall_migration` to define the forward and backward logic. This gives you direct access to the collection.

    ```python
    # migrations/xxxxxxxx_sample_collection_date_to_datetime.py
    from beanie import free_fall_migration, Document
    from datetime import datetime
    from pydantic import BaseModel

    # A dummy Document is needed to anchor the migration and get access to the collection.
    # It's not used for validation in a free-fall migration.
    class SampleDocument(Document, BaseModel):
        class Settings:
            name = "samples"

    class Forward:
        @free_fall_migration(document_models=[SampleDocument])
        async def sample_collection_date_to_datetime(self, session):
            collection = SampleDocument.get_motor_collection()
            # Find all documents where sampleCollectionDate is a string
            query = {"sampleCollectionDate": {"$type": "string"}}
            async for doc in collection.find(query, session=session):
                doc_id = doc["_id"]
                date_str = doc["sampleCollectionDate"]
                try:
                    # Attempt to parse the string as an ISO 8601 datetime
                    new_date = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
                    await collection.update_one(
                        {"_id": doc_id},
                        {"$set": {"sampleCollectionDate": new_date}},
                        session=session
                    )
                except (ValueError, TypeError):
                    # Handle cases where the string is not a valid date
                    print(f"  [SKIPPED] Doc {doc_id}: Value '{date_str}' is not a valid date format.")

    class Backward:
        @free_fall_migration(document_models=[SampleDocument])
        async def sample_collection_date_to_str(self, session):
            collection = SampleDocument.get_motor_collection()
            # Find all documents where sampleCollectionDate is a datetime (BSON type "date")
            query = {"sampleCollectionDate": {"$type": "date"}}
            async for doc in collection.find(query, session=session):
                doc_id = doc["_id"]
                new_date_str = doc["sampleCollectionDate"].isoformat()
                await collection.update_one(
                    {"_id": doc_id},
                    {"$set": {"sampleCollectionDate": new_date_str}},
                    session=session
                )
    ```

4.  **Apply the migration:**
    ```bash
    PYTHONPATH=src beanie migrate -uri "mongodb://root:password@localhost:27017" -db "cancer-genomics" -p migrations --no-use-transaction
    ```
