from app.monitoring.metrics import (
    INCIDENTS_OPENED,
    INCIDENTS_RESOLVED,
    REGISTERED_SERVICES,
)

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.models import Service, HealthCheck, Incident
from app.monitoring.checker import CheckResult
from app.monitoring.engine import monitor_services
from app.services.incident_policy import evaluate_health


async def persist_result(
    db: AsyncSession,
    service_id: int,
    result: CheckResult,
):
    query = (
        select(Service)
        .where(Service.id == service_id)
        .with_for_update()
    )

    service = await db.scalar(query)

    if service is None or service.url != result.url:
        return

    incident_query = select(Incident).where(
        Incident.service_id == service_id,
        Incident.status == "open",
    )

    incident = await db.scalar(incident_query)

    decision = evaluate_health(
        is_healthy=result.is_healthy,
        consecutive_failures=service.consecutive_failures,
        has_open_incident=incident is not None,
    )

    service.status = decision.status
    service.consecutive_failures = (
        decision.consecutive_failures
    )

    health_check = HealthCheck(
        service_id=service_id,
        status_code=result.status_code,
        response_time_ms=result.response_time_ms,
        is_healthy=result.is_healthy,
        error_message=result.error_message,
    )

    db.add(health_check)

    if decision.open_incident:
        db.add(
            Incident(
                service_id=service_id,
                status="open",
                description=(
                    f"{service.name} failed "
                    f"{decision.consecutive_failures} "
                    "consecutive health checks."
                ),
            )
        )

    if decision.resolve_incident and incident:
        incident.status = "resolved"
        incident.resolved_at = datetime.now(timezone.utc)

    await db.commit()

    if decision.open_incident:
        INCIDENTS_OPENED.inc()

    if decision.resolve_incident and incident:
        INCIDENTS_RESOLVED.inc()


async def run_monitoring_cycle():
    async with AsyncSessionLocal() as db:
        rows = await db.execute(
            select(Service.id, Service.url)
            .order_by(Service.id)
        )
        services = rows.all()

    REGISTERED_SERVICES.set(len(services))

    if not services:
        return 0

    results = await monitor_services(
        [service.url for service in services]
    )

    for service, result in zip(services, results):
        async with AsyncSessionLocal() as db:
            await persist_result(
                db, service.id, result
            )

    return len(results)
