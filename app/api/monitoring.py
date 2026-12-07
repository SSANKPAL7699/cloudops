from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models import Incident, HealthCheck
from app.schemas.monitoring import (
    IncidentResponse,
    HealthCheckResponse,
)


router = APIRouter(
    prefix="/api/v1",
    tags=["Monitoring"],
)


@router.get(
    "/incidents",
    response_model=list[IncidentResponse],
)
async def list_incidents(
    status: str | None = None,
    service_id: int | None = None,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    query = select(Incident)

    if status is not None:
        query = query.where(
            Incident.status == status
        )

    if service_id is not None:
        query = query.where(
            Incident.service_id == service_id
        )

    query = (
        query.order_by(
            Incident.started_at.desc(),
            Incident.id.desc(),
        )
        .offset(offset)
        .limit(limit)
    )

    result = await db.execute(query)
    return result.scalars().all()


@router.get(
    "/health-checks",
    response_model=list[HealthCheckResponse],
)
async def list_health_checks(
    service_id: int | None = None,
    is_healthy: bool | None = None,
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    query = select(HealthCheck)

    if service_id is not None:
        query = query.where(
            HealthCheck.service_id == service_id
        )

    if is_healthy is not None:
        query = query.where(
            HealthCheck.is_healthy == is_healthy
        )

    query = (
        query.order_by(
            HealthCheck.checked_at.desc(),
            HealthCheck.id.desc(),
        )
        .offset(offset)
        .limit(limit)
    )

    result = await db.execute(query)
    return result.scalars().all()
