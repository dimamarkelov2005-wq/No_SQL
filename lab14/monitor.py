#!/usr/bin/env python3
"""
Lab 14 — Client-side metrics collector for NoSQL monitoring.
Variant 4: Online store — product_id: read product card.
"""

import os
import csv
import time
import random
from datetime import datetime, timezone

from pymongo import MongoClient

# Prefer environment variable; fall back to local educational instance
uri = os.getenv("MONGO_URI", "mongodb://localhost:27017")
client = MongoClient(uri, serverSelectionTimeoutMS=3000)
client.admin.command("ping")

db = client.lab14_monitoring
coll = db.products

# Clean only educational documents
coll.delete_many({"source": "lab14"})

# Insert 500 synthetic product records (within 300–1000 range)
random.seed(14)
products = [
    {
        "source": "lab14",
        "product_id": i,
        "name": f"Product-{i}",
        "category": random.choice(["electronics", "clothing", "books", "home"]),
        "price": round(random.uniform(5.0, 499.99), 2),
        "stock": random.randint(0, 200),
        "status": "ok",
    }
    for i in range(500)
]
coll.insert_many(products)
print(f"Inserted {len(products)} synthetic products.")

# Collect 200 client-side latency measurements (within 120–300)
N_REQUESTS = 200
with open("metrics.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["timestamp", "latency_ms", "success", "product_id"])

    for _ in range(N_REQUESTS):
        product_id = random.randrange(500)
        started = time.perf_counter()
        success = 1
        try:
            doc = coll.find_one({"source": "lab14", "product_id": product_id})
            if doc is None:
                success = 0
        except Exception:
            success = 0
        elapsed_ms = (time.perf_counter() - started) * 1000
        writer.writerow([
            datetime.now(timezone.utc).isoformat(),
            round(elapsed_ms, 3),
            success,
            product_id,
        ])

client.close()
print(f"Wrote {N_REQUESTS} measurements to metrics.csv")
