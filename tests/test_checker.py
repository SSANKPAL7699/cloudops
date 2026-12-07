import httpx
import pytest

from app.monitoring.checker import check_service


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "status_code, expected",
    [
        (200, True),
        (204, True),
        (301, False),
        (404, False),
        (500, False),
        (503, False),
    ],
)
async def test_http_status(status_code, expected):
    def handler(request):
        return httpx.Response(status_code)

    transport = httpx.MockTransport(handler)

    async with httpx.AsyncClient(
        transport=transport
    ) as client:
        result = await check_service(
            "http://test.local/health", client
        )

    assert result.is_healthy == expected
    assert result.status_code == status_code
    assert result.response_time_ms >= 0


@pytest.mark.asyncio
async def test_connection_failure():
    def handler(request):
        raise httpx.ConnectError(
            "Connection refused", request=request
        )

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    ) as client:
        result = await check_service(
            "http://test.local/health", client
        )

    assert not result.is_healthy
    assert result.status_code is None
    assert result.error_message


@pytest.mark.asyncio
async def test_request_timeout():
    def handler(request):
        raise httpx.ReadTimeout(
            "Request timed out", request=request
        )

    async with httpx.AsyncClient(
        transport=httpx.MockTransport(handler)
    ) as client:
        result = await check_service(
            "http://test.local/health", client
        )

    assert not result.is_healthy
    assert result.status_code is None
    assert result.error_message
