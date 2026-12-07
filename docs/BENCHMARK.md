# CloudOps Performance Benchmark

Date: December 7, 2026

## Environment

- MacBook Air
- Python 3.12.12
- FastAPI
- HTTPX
- asyncio
- Local simulated HTTP service

## Methodology

20 HTTP health checks against a local service
with a simulated two-second response delay.

Sequential concurrency limit: 1
Concurrent execution limit: 20

## Results

| Metric | Result |
|---|---:|
| Sequential execution | 40.14 seconds |
| Concurrent execution | 2.06 seconds |
| Speedup | 19.50x |
| Execution time reduction | 94.87% |
| Successful requests | 100% |

## Reproduce

Start the demo service:

    python -m uvicorn demo_services.mock_service:app --port 8001

Run the benchmark:

    python -m demo_services.benchmark

## Limitations

This is a single controlled local benchmark
against one simulated service, not a production
distributed workload. Results may vary depending
on hardware, network conditions and service latency.
