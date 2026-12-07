import asyncio

import httpx

from app.monitoring.checker import check_service
from app.services.incident_policy import evaluate_health


BASE_URL = "http://127.0.0.1:8001"


async def main():
    failures = 0
    incident_open = False
    opened = 0
    resolved = 0

    scenarios = [
        "healthy",
        "slow",
        "failure",
        "failure",
        "failure",
        "failure",
        "healthy",
    ]

    async with httpx.AsyncClient() as client:
        try:
            for step, mode in enumerate(scenarios, 1):
                response = await client.put(
                    f"{BASE_URL}/mode",
                    json={"mode": mode},
                )
                response.raise_for_status()

                result = await check_service(
                    f"{BASE_URL}/health",
                    client,
                )

                decision = evaluate_health(
                    result.is_healthy,
                    failures,
                    incident_open,
                )

                failures = decision.consecutive_failures

                if decision.open_incident:
                    incident_open = True
                    opened += 1

                if decision.resolve_incident:
                    incident_open = False
                    resolved += 1

                print(
                    f"Step {step} | "
                    f"Mode: {mode:8} | "
                    f"HTTP: {result.status_code} | "
                    f"Latency: {result.response_time_ms:.2f} ms | "
                    f"Status: {decision.status:8} | "
                    f"Failures: {failures} | "
                    f"Incident open: {incident_open}"
                )

            assert opened == 1
            assert resolved == 1
            assert failures == 0
            assert not incident_open

            print("\nSimulation completed successfully")
            print(f"Incidents opened: {opened}")
            print(f"Incidents resolved: {resolved}")
            print("Duplicate incidents prevented")

        finally:
            await client.put(
                f"{BASE_URL}/mode",
                json={"mode": "healthy"},
            )


if __name__ == "__main__":
    asyncio.run(main())
