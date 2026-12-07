import asyncio

import pytest

from app.monitoring.checker import CheckResult
from app.monitoring.engine import monitor_services


@pytest.mark.asyncio
async def test_empty_service_list():
    results = await monitor_services([])
    assert results == []


@pytest.mark.asyncio
async def test_invalid_concurrency():
    with pytest.raises(ValueError):
        await monitor_services(
            [], max_concurrency=0
        )


@pytest.mark.asyncio
async def test_concurrency_limit(monkeypatch):
    active = 0
    peak = 0

    async def fake_check(url, client):
        nonlocal active, peak

        active += 1
        peak = max(peak, active)

        try:
            await asyncio.sleep(0.01)

            return CheckResult(
                url=url,
                is_healthy=True,
                status_code=200,
                response_time_ms=10.0,
            )
        finally:
            active -= 1

    monkeypatch.setattr(
        "app.monitoring.engine.check_service",
        fake_check,
    )

    urls = [
        f"http://service-{i}.local/health"
        for i in range(12)
    ]

    results = await monitor_services(
        urls, max_concurrency=3
    )

    assert len(results) == 12
    assert peak == 3
    assert all(r.is_healthy for r in results)
    assert [r.url for r in results] == urls
