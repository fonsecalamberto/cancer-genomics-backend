from fastapi import APIRouter, UploadFile, File, HTTPException, Path
from minio import Minio
from minio.error import S3Error
from fastapi.responses import StreamingResponse
from datetime import timedelta
from pydantic import StrictStr, Field
from typing_extensions import Annotated

from cancer_genomics_api.models.order import Order  # Pydantic model
from cancer_genomics_api.apis.orders_api_base import BaseOrdersApi
from openapi_server.impl.odm_models import OrderDocument, SampleDocument, BatchOrderDocument 

router = APIRouter()

minio_client = Minio(
    "localhost:9000",
    access_key="minioadmin",
    secret_key="minioadmin",
    secure=False
)

BUCKET_NAME = "files"

# Ensure bucket exists
try:
    if not minio_client.bucket_exists(BUCKET_NAME):
        minio_client.make_bucket(BUCKET_NAME)
except S3Error as err:
    print(err)

@router.post("/upload", tags=["MinIO"])
async def upload_file(file: UploadFile = File(...)):
    try:
        result = minio_client.put_object(
            BUCKET_NAME,
            file.filename,
            file.file,
            length=-1,
            part_size=10*1024*1024
        )
        return {"filename": file.filename, "etag": result.etag}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/download/{filename}", tags=["MinIO"])
def download_file(filename: str):
    try:
        file_obj = minio_client.get_object(BUCKET_NAME, filename)
        # Set correct media type for PDF
        media_type = "application/pdf" if filename.lower().endswith(".pdf") else "application/octet-stream"
        headers = {
            "Content-Disposition": f'attachment; filename="{filename}"'
        }
        return StreamingResponse(file_obj, media_type=media_type, headers=headers)
    except Exception as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/presigned/download/{filename}", tags=["MinIO"])
def get_presigned_download_url(filename: str):
    """
    Generate a presigned URL for downloading a file from MinIO.
    """
    try:
        url = minio_client.presigned_get_object(BUCKET_NAME, filename, expires=timedelta(hours=1))
        return {"url": url}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/orders/{order_id}/presigned/upload/{filename}", tags=["MinIO"])
async def get_presigned_upload_url(
    order_id: Annotated[StrictStr, Field(description="Order ID")] = Path(..., description="Order ID"),
    filename: str = Path(..., description="Filename to upload")
):
    """
    Generate a presigned URL for uploading a file to MinIO and tie it to an order.
    """
    # Use the BaseOrdersApi subclass to get the order
    if not BaseOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    order: Order = await BaseOrdersApi.subclasses[0]().get_order_by_id(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    url = minio_client.presigned_put_object(BUCKET_NAME, filename, expires=timedelta(hours=1))

    # Save the fileKey (filename) in the order (you may need to update your DB model here)
    # If you have an OrderDocument, update it as before; if not, you may need to implement this logic in your OrdersApiImpl

    return {"url": url}

@router.post("/orders/{order_id}/confirm-upload/{filename}", tags=["MinIO"])
async def confirm_upload(order_id: str, filename: str):
    # Optionally: Check if file exists in MinIO
    found = minio_client.stat_object(BUCKET_NAME, filename)
    if not found:
        raise HTTPException(status_code=404, detail="File not found in MinIO")
    # Now update the order in the DB
    if not BaseOrdersApi.subclasses:
        raise HTTPException(status_code=500, detail="Not implemented")
    order: Order = await BaseOrdersApi.subclasses[0]().get_order_by_id(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    # Here, update the order in your DB (you may need to use your ODM/ORM)
    # Example if you have an OrderDocument:
    order_doc = await OrderDocument.get(order_id)
    order_doc.file_key = filename
    await order_doc.save()

    # Update sample statuses to PROCESSING when file is uploaded
    if order_doc.samples:
        print(f"[FILE-UPLOAD] Order {order_id} file uploaded: {filename}")
        print(f"[FILE-UPLOAD] Will update {len(order_doc.samples)} sample(s) to status: PROCESSING")
        for sample_ref in order_doc.samples:
            try:
                # Handle both dict and SampleReference object formats
                sample_id = sample_ref['id'] if isinstance(sample_ref, dict) else sample_ref.id
                print(f"[FILE-UPLOAD] Fetching sample {sample_id}...")
                sample = await SampleDocument.get(sample_id)
                if sample:
                    old_status = sample.status
                    sample.status = "PROCESSING"
                    await sample.save()
                    print(f"[FILE-UPLOAD] ✓ Sample {sample_id} status updated: {old_status} -> PROCESSING")
                else:
                    print(f"[FILE-UPLOAD] ✗ Sample {sample_id} not found in database")
            except Exception as e:
                sample_id_str = sample_ref.get('id', sample_ref) if isinstance(sample_ref, dict) else getattr(sample_ref, 'id', sample_ref)
                print(f"[FILE-UPLOAD] ✗ Failed to update sample {sample_id_str}: {e}")
    else:
        print(f"[FILE-UPLOAD] Order {order_id} has no samples to update")

    # Note: BatchOrder status is NOT automatically updated to COMPLETE here.
    # User must manually approve all files via the approval endpoint.

    return {"message": "Order updated with fileKey"}

@router.post("/batch-orders/{batch_order_id}/approve-complete", tags=["MinIO"])
async def approve_batch_complete(batch_order_id: str):
    """
    Mark a batch order and its orders with files as COMPLETE after manual approval.
    Only approves orders that have files uploaded. Orders without files are skipped.
    """
    try:
        # Get the batch order
        batch_order = await BatchOrderDocument.get(batch_order_id)
        if not batch_order:
            raise HTTPException(status_code=404, detail="Batch order not found")

        # Get all orders with FOR_APPROVAL status for this batch
        all_orders = await OrderDocument.find({
            "batchOrder.id": batch_order_id,
            "status": "FOR_APPROVAL"
        }).to_list()

        if not all_orders:
            raise HTTPException(status_code=400, detail="No orders with FOR_APPROVAL status found for this batch")

        # Separate orders with and without files
        print(f"[BATCH-APPROVAL] Processing {len(all_orders)} orders:")
        orders_with_files = []
        orders_without_files = []

        for order in all_orders:
            file_key = getattr(order, 'file_key', None)
            print(f"[BATCH-APPROVAL]   Order {order.id}: file_key = {repr(file_key)}")
            if file_key:
                orders_with_files.append(order)
            else:
                orders_without_files.append(order)

        if not orders_with_files:
            raise HTTPException(
                status_code=400,
                detail="No orders have files uploaded yet. Upload files before approving."
            )

        # Approve only orders with files
        print(f"[BATCH-APPROVAL] Approving {len(orders_with_files)} order(s) with files")
        if orders_without_files:
            print(f"[BATCH-APPROVAL] Skipping {len(orders_without_files)} order(s) without files")

        # Update BatchOrder status
        old_batch_status = batch_order.status
        batch_order.status = "COMPLETE"
        await batch_order.save()
        print(f"[BATCH-APPROVAL] ✓ BatchOrder {batch_order_id}: {old_batch_status} -> COMPLETE")

        # Update only orders with files to COMPLETE
        for order in orders_with_files:
            old_order_status = order.status
            order.status = "COMPLETE"
            await order.save()
            print(f"[BATCH-APPROVAL] ✓ Order {order.id}: {old_order_status} -> COMPLETE")

            # Update sample statuses to PROCESSED
            if order.samples:
                for sample_ref in order.samples:
                    try:
                        sample_id = sample_ref['id'] if isinstance(sample_ref, dict) else sample_ref.id
                        sample = await SampleDocument.get(sample_id)
                        if sample:
                            old_sample_status = sample.status
                            sample.status = "PROCESSED"
                            await sample.save()
                            print(f"[BATCH-APPROVAL] ✓ Sample {sample_id}: {old_sample_status} -> PROCESSED")
                    except Exception as e:
                        print(f"[BATCH-APPROVAL] ✗ Failed to update sample: {e}")

        return {
            "message": "Batch approved successfully",
            "batchOrderId": batch_order_id,
            "ordersCompleted": len(orders_with_files),
            "ordersSkipped": len(orders_without_files)
        }

    except HTTPException:
        raise
    except Exception as e:
        print(f"[BATCH-APPROVAL] ✗ Failed to approve batch: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/orders/{order_id}/file", tags=["MinIO"])
async def delete_order_file(order_id: str):
    """
    Delete a file associated with an order and update the order document
    """
    try:
        # Get the order first
        order_doc = await OrderDocument.get(order_id)
        if not order_doc:
            raise HTTPException(status_code=404, detail="Order not found")

        if not order_doc.file_key:
            raise HTTPException(status_code=404, detail="No file associated with this order")

        # Delete from MinIO
        try:
            minio_client.remove_object(BUCKET_NAME, order_doc.file_key)
        except S3Error as e:
            # If file doesn't exist in MinIO, continue to update database
            print(f"MinIO deletion error: {e}")

        # Update the order document to remove file reference
        order_doc.file_key = None
        await order_doc.save()

        # Revert sample statuses back to FOR PROCESSING when file is deleted
        if order_doc.samples:
            print(f"[FILE-DELETE] Order {order_id} file deleted")
            print(f"[FILE-DELETE] Will revert {len(order_doc.samples)} sample(s) to status: FOR PROCESSING")
            for sample_ref in order_doc.samples:
                try:
                    sample_id = sample_ref['id'] if isinstance(sample_ref, dict) else sample_ref.id
                    sample = await SampleDocument.get(sample_id)
                    if sample:
                        old_status = sample.status
                        sample.status = "FOR PROCESSING"
                        await sample.save()
                        print(f"[FILE-DELETE] ✓ Sample {sample_id} status reverted: {old_status} -> FOR PROCESSING")
                except Exception as e:
                    sample_id_str = sample_ref.get('id', sample_ref) if isinstance(sample_ref, dict) else getattr(sample_ref, 'id', sample_ref)
                    print(f"[FILE-DELETE] ✗ Failed to revert sample {sample_id_str}: {e}")

        # Note: BatchOrder status remains CONFIRMED (not reverted) when file is deleted
        # BatchOrder only has 3 statuses: ORDERED -> CONFIRMED -> COMPLETE
        # It stays CONFIRMED throughout the workflow until final approval
        print(f"[FILE-DELETE] BatchOrder status remains CONFIRMED (no change on file deletion)")

        return {"message": "File deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))