import asyncio

import structlog

from app.core.config import settings
from app.monitoring.metrics import MONITORING_CYCLES
from app.services.monitoring_service import (
    run_monitoring_cycle,
)


logger = structlog.get_logger()


async def monitoring_loop():
    logger.info(
        "monitoring_scheduler_started",
        interval=settings.monitor_interval_seconds,
    )

    while True:
        try:
            checked = await run_monitoring_cycle()

            MONITORING_CYCLES.labels(
                outcome="success"
            ).inc()

            logger.info(
                "monitoring_cycle_completed",
                services_checked=checked,
            )

        except asyncio.CancelledError:
            raise

        except Exception:
            MONITORING_CYCLES.labels(
                outcome="failure"
            ).inc()

            logger.exception(
                "monitoring_cycle_failed"
            )

        await asyncio.sleep(
            settings.monitor_interval_seconds
        )
