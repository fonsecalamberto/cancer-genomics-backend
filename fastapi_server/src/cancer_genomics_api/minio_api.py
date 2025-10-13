from fastapi import APIRouter, UploadFile, File, HTTPException, Path
from minio import Minio
from minio.error import S3Error
from fastapi.responses import StreamingResponse
from datetime import timedelta
from pydantic import StrictStr, Field
from typing_extensions import Annotated

from cancer_genomics_api.models.order import Order  # Pydantic model
from cancer_genomics_api.apis.orders_api_base import BaseOrdersApi
from openapi_server.impl.odm_models import OrderDocument 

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
    # If not, implement the update logic in your OrdersApiImpl
    return {"message": "Order updated with fileKey"}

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

        return {"message": "File deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))