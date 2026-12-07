from prometheus_client import Counter, Gauge, Histogram


HEALTH_CHECKS_TOTAL = Counter(
    "cloudops_health_checks_total",
    "Total number of completed health checks",
    ["outcome"],
)

RESPONSE_TIME = Histogram(
    "cloudops_response_time_seconds",
    "Service health check response time",
    buckets=(
        0.005, 0.01, 0.025, 0.05,
        0.1, 0.25, 0.5, 1, 2, 5, 10,
    ),
)

INCIDENTS_OPENED = Counter(
    "cloudops_incidents_opened_total",
    "Total incidents opened",
)

INCIDENTS_RESOLVED = Counter(
    "cloudops_incidents_resolved_total",
    "Total incidents resolved",
)

REGISTERED_SERVICES = Gauge(
    "cloudops_registered_services",
    "Number of registered services",
)

MONITORING_CYCLES = Counter(
    "cloudops_monitoring_cycles_total",
    "Total monitoring cycles",
    ["outcome"],
)
