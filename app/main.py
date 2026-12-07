import asyncio
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI
from prometheus_client import make_asgi_app

from app.api.services import router as services_router
from app.api.monitoring import router as monitoring_router
from app.core.config import settings
from app.db.session import engine
from app.monitoring import metrics
from app.monitoring.scheduler import monitoring_loop


@asynccontextmanager
async def lifespan(app: FastAPI):
    monitoring_task = asyncio.create_task(
        monitoring_loop()
    )

    try:
        yield
    finally:
        monitoring_task.cancel()

        with suppress(asyncio.CancelledError):
            await monitoring_task

        await engine.dispose()


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description=(
        "Cloud infrastructure monitoring "
        "and incident management platform."
    ),
    lifespan=lifespan,
)

app.include_router(services_router)
app.include_router(monitoring_router)

app.mount("/metrics", make_asgi_app())


@app.get("/")
async def root():
    return {
        "application": settings.app_name,
        "version": settings.app_version,
        "environment": settings.environment,
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "service": settings.app_name,
    }
