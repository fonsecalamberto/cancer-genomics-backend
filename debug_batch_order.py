#!/usr/bin/env python3
"""
Debug script to check batch order status and orders
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient

BATCH_ORDER_ID = "695cb77b1cf37613ab21648e"

async def debug_batch():
    # Connect to MongoDB
    client = AsyncIOMotorClient("mongodb://localhost:27017")
    db = client["cancer_genomics"]

    # Get the batch order
    batch_order = await db.batch_orders.find_one({"_id": BATCH_ORDER_ID})
    print(f"\n=== Batch Order {BATCH_ORDER_ID} ===")
    if not batch_order:
        print("❌ Batch order NOT FOUND")
        return

    print(f"✓ Batch order found")
    print(f"  Status: {batch_order.get('status', 'N/A')}")
    print(f"  Institute: {batch_order.get('institute', {}).get('name', 'N/A')}")

    # Get all orders for this batch
    orders = await db.orders.find({"batchOrder.id": BATCH_ORDER_ID}).to_list(length=None)
    print(f"\n=== Orders for this Batch ===")
    print(f"Total orders: {len(orders)}")

    if not orders:
        print("❌ NO ORDERS FOUND - This is why you're getting 400!")
        return

    # Check which orders have files
    orders_with_files = []
    orders_without_files = []

    for order in orders:
        order_id = order.get("_id")
        file_key = order.get("file_key") or order.get("fileKey")
        status = order.get("status", "N/A")

        if file_key:
            orders_with_files.append(order_id)
            print(f"  ✓ Order {order_id}: HAS FILE (status: {status})")
        else:
            orders_without_files.append(order_id)
            print(f"  ❌ Order {order_id}: NO FILE (status: {status})")

    print(f"\n=== Summary ===")
    print(f"Orders with files: {len(orders_with_files)}")
    print(f"Orders without files: {len(orders_without_files)}")

    if orders_without_files:
        print(f"\n❌ CANNOT APPROVE: {len(orders_without_files)} order(s) are missing files")
        print("These orders need files uploaded first:")
        for order_id in orders_without_files:
            print(f"  - {order_id}")
    else:
        print("\n✓ All orders have files - approval should work!")

if __name__ == "__main__":
    asyncio.run(debug_batch())
