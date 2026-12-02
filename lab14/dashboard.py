#!/usr/bin/env python3
"""
Lab 14 — SLI calculation and dashboard generation.
"""

import csv
from pathlib import Path
from datetime import datetime

import matplotlib.pyplot as plt

# Load measurements
with open("metrics.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

lat = [float(r["latency_ms"]) for r in rows if r["success"] == "1"]
errors = sum(1 for r in rows if r["success"] != "1")
total = len(rows)
error_rate = (errors / total * 100) if total else 0.0

lat_sorted = sorted(lat)


def pct(values, q):
    """Discrete percentile estimator (nearest-rank style)."""
    if not values:
        return None
    idx = min(len(values) - 1, max(0, int((len(values) - 1) * q + 0.5)))
    return values[idx]


p50 = pct(lat_sorted, 0.50)
p95 = pct(lat_sorted, 0.95)
p99 = pct(lat_sorted, 0.99)

# Throughput: approximate from timestamps (wall-clock duration of the run)
timestamps = [r["timestamp"] for r in rows]
if len(timestamps) >= 2:
    t0 = datetime.fromisoformat(timestamps[0].replace("Z", "+00:00"))
    t1 = datetime.fromisoformat(timestamps[-1].replace("Z", "+00:00"))
    duration_s = max((t1 - t0).total_seconds(), 0.001)
    throughput = total / duration_s
else:
    throughput = 0.0

print("=" * 50)
print("CLIENT-SIDE SLI SUMMARY")
print("=" * 50)
print(f"Requests:     {total}")
print(f"Errors:       {errors}")
print(f"Error rate:   {error_rate:.2f} %")
print(f"P50:          {p50:.3f} ms")
print(f"P95:          {p95:.3f} ms")
print(f"P99:          {p99:.3f} ms")
print(f"Throughput:   {throughput:.1f} req/s  (approx.)")
print("=" * 50)

# Charts directory
Path("charts").mkdir(exist_ok=True)

# 1. Latency over request sequence
plt.figure(figsize=(9, 4))
plt.plot(range(1, len(lat) + 1), lat, linewidth=0.8, color="#2563eb")
plt.xlabel("Request number")
plt.ylabel("Latency, ms")
plt.title("Latency of successful product reads")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig("charts/latency.png", dpi=160)
plt.close()

# 2. Histogram of latencies
plt.figure(figsize=(8, 4))
plt.hist(lat, bins=20, color="#3b82f6", edgecolor="white")
plt.xlabel("Latency, ms")
plt.ylabel("Number of requests")
plt.title("Distribution of latencies")
plt.tight_layout()
plt.savefig("charts/histogram.png", dpi=160)
plt.close()

# 3. Success / Error bar chart
plt.figure(figsize=(6, 4))
plt.bar(["Success", "Error"], [total - errors, errors], color=["#22c55e", "#ef4444"])
plt.ylabel("Requests")
plt.title("Request outcomes")
plt.tight_layout()
plt.savefig("charts/results.png", dpi=160)
plt.close()

print("Charts saved to charts/: latency.png, histogram.png, results.png")
