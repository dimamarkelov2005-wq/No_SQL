"""Микробенчмарк по методике лабораторной (раздел 6)."""
from time import perf_counter
from math import ceil
from src.db import get_collection, close_client
from src.config import MONGO_URI

def run_benchmark(label: str, iterations: int = 200):
    coll = get_collection()
    # прогрев
    for _ in range(30):
        coll.find_one({"studentId": 1001})

    latencies = []
    errors = 0
    start = perf_counter()

    for i in range(iterations):
        t0 = perf_counter()
        try:
            coll.find_one({"studentId": 1001 + (i % 100)})
            latencies.append((perf_counter() - t0) * 1000)
        except Exception:
            errors += 1

    elapsed = perf_counter() - start
    latencies.sort()

    def percentile(p):
        if not latencies:
            return None
        idx = ceil(p * len(latencies)) - 1
        return round(latencies[idx], 3)

    print(f"\n=== {label} ===")
    print(f"P50: {percentile(0.5)} мс")
    print(f"P95: {percentile(0.95)} мс")
    print(f"P99: {percentile(0.99)} мс")
    print(f"ops/s: {round(len(latencies) / elapsed, 1)}")
    print(f"errors: {errors}")

if __name__ == "__main__":
    print(f"MONGO_URI = {MONGO_URI}")
    run_benchmark("Базовая конфигурация (с индексом)")
    close_client()
