from dataclasses import dataclass

from app.core.config import settings


@dataclass(frozen=True)
class IncidentDecision:
    status: str
    consecutive_failures: int
    open_incident: bool = False
    resolve_incident: bool = False


def evaluate_health(
    is_healthy: bool,
    consecutive_failures: int,
    has_open_incident: bool,
) -> IncidentDecision:

    if is_healthy:
        return IncidentDecision(
            status="healthy",
            consecutive_failures=0,
            resolve_incident=has_open_incident,
        )

    failures = consecutive_failures + 1

    if failures >= settings.failure_threshold:
        return IncidentDecision(
            status="down",
            consecutive_failures=failures,
            open_incident=not has_open_incident,
        )

    return IncidentDecision(
        status="degraded",
        consecutive_failures=failures,
    )
