import asyncio
from time import perf_counter

import httpx

from app.monitoring.engine import monitor_services


BASE_URL = "http://127.0.0.1:8001"
TOTAL_CHECKS = 20


async def main():
    urls = [f"{BASE_URL}/health"] * TOTAL_CHECKS

    async with httpx.AsyncClient() as client:
        response = await client.put(
            f"{BASE_URL}/mode",
            json={"mode": "slow"},
        )
        response.raise_for_status()

        try:
            print(f"Benchmarking {TOTAL_CHECKS} requests")

            print("Running sequential monitoring...")
            start = perf_counter()

            sequential = await monitor_services(
                urls, max_concurrency=1
            )

            sequential_time = perf_counter() - start

            print("Running concurrent monitoring...")
            start = perf_counter()

            concurrent = await monitor_services(
                urls, max_concurrency=20
            )

            concurrent_time = perf_counter() - start

            assert all(r.is_healthy for r in sequential)
            assert all(r.is_healthy for r in concurrent)

            speedup = sequential_time / concurrent_time
            reduction = (
                1 - concurrent_time / sequential_time
            ) * 100

            print("\nBenchmark Results")
            print("-" * 40)
            print(f"Total requests: {TOTAL_CHECKS}")
            print(f"Sequential: {sequential_time:.2f}s")
            print(f"Concurrent: {concurrent_time:.2f}s")
            print(f"Speedup: {speedup:.2f}x")
            print(f"Time reduction: {reduction:.2f}%")
            print("All health checks successful")

        finally:
            await client.put(
                f"{BASE_URL}/mode",
                json={"mode": "healthy"},
            )


if __name__ == "__main__":
    asyncio.run(main())
