from dataclasses import dataclass
from time import perf_counter

import httpx

from app.core.config import settings


@dataclass
class CheckResult:
    url: str
    is_healthy: bool
    status_code: int | None
    response_time_ms: float
    error_message: str | None = None


async def check_service(
    url: str,
    client: httpx.AsyncClient,
) -> CheckResult:

    start = perf_counter()

    try:
        response = await client.get(
            url,
            timeout=settings.request_timeout_seconds,
        )

        elapsed = (perf_counter() - start) * 1000

        return CheckResult(
            url=url,
            is_healthy=200 <= response.status_code < 300,
            status_code=response.status_code,
            response_time_ms=round(elapsed, 2),
        )

    except httpx.RequestError as exc:
        elapsed = (perf_counter() - start) * 1000

        return CheckResult(
            url=url,
            is_healthy=False,
            status_code=None,
            response_time_ms=round(elapsed, 2),
            error_message=(
                str(exc) or type(exc).__name__
            )[:500],
        )
