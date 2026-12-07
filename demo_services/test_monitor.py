import asyncio
from dataclasses import asdict
import json

from app.monitoring.engine import monitor_services


async def main():
    urls = [
        "http://127.0.0.1:8000/health",
        "http://127.0.0.1:8000/nonexistent",
        "http://127.0.0.1:9999/health",
    ]

    results = await monitor_services(urls)

    for result in results:
        print(json.dumps(asdict(result), indent=2))


if __name__ == "__main__":
    asyncio.run(main())
