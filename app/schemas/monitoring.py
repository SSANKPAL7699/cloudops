from datetime import datetime

from pydantic import BaseModel, ConfigDict


class IncidentResponse(BaseModel):
    id: int
    service_id: int
    status: str
    description: str
    started_at: datetime
    resolved_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class HealthCheckResponse(BaseModel):
    id: int
    service_id: int
    status_code: int | None
    response_time_ms: float
    is_healthy: bool
    error_message: str | None
    checked_at: datetime

    model_config = ConfigDict(from_attributes=True)
