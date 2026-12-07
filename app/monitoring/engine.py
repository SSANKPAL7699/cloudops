import asyncio

import httpx

from app.monitoring.checker import (
    CheckResult,
    check_service,
)
from app.monitoring.metrics import (
    HEALTH_CHECKS_TOTAL,
    RESPONSE_TIME,
)


async def monitor_services(
    urls: list[str],
    max_concurrency: int = 20,
) -> list[CheckResult]:

    if max_concurrency < 1:
        raise ValueError(
            "max_concurrency must be positive"
        )

    semaphore = asyncio.Semaphore(max_concurrency)

    async with httpx.AsyncClient(
        follow_redirects=False,
    ) as client:

        async def bounded_check(url: str):
            async with semaphore:
                result = await check_service(
                    url, client
                )

                outcome = (
                    "success"
                    if result.is_healthy
                    else "failure"
                )

                HEALTH_CHECKS_TOTAL.labels(
                    outcome=outcome
                ).inc()

                RESPONSE_TIME.observe(
                    result.response_time_ms / 1000
                )

                return result

        tasks = [
            bounded_check(url)
            for url in urls
        ]

        return await asyncio.gather(*tasks)
